#!/usr/bin/env python3
"""Measure HOME activity cold/warm start latency via ADB am start."""

from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
import time


def _adb(target: str, *args: str) -> str:
  proc = subprocess.run(
    ["adb", "-s", target, *args],
    capture_output=True,
    text=True,
    check=False,
  )
  if proc.returncode != 0:
    raise RuntimeError((proc.stderr or proc.stdout or "adb error").strip())
  return (proc.stdout or "").strip()


def resolve_home(target: str) -> str:
  out = _adb(
    target,
    "shell",
    "cmd",
    "package",
    "resolve-activity",
    "--brief",
    "-a",
    "android.intent.action.MAIN",
    "-c",
    "android.intent.category.HOME",
  )
  line = out.splitlines()[-1].strip()
  if "/" not in line:
    raise RuntimeError(f"Could not resolve HOME: {out}")
  return line


def measure_start_ms(target: str, component: str) -> float:
  t0 = time.perf_counter()
  out = _adb(
    target,
    "shell",
    "am",
    "start",
    "-W",
    "-n",
    component,
  )
  elapsed = (time.perf_counter() - t0) * 1000.0
  for pattern in (
    r"TotalTime:\s*(\d+)",
    r"WaitTime:\s*(\d+)",
  ):
    m = re.search(pattern, out)
    if m:
      return float(m.group(1))
  return elapsed


def main() -> int:
  parser = argparse.ArgumentParser(description="HOME start latency benchmark")
  parser.add_argument("target", help="ADB host:port")
  parser.add_argument("--samples", type=int, default=5)
  parser.add_argument("--json", action="store_true")
  args = parser.parse_args()

  component = resolve_home(args.target)
  samples: list[float] = []
  for i in range(args.samples):
    if i:
      time.sleep(0.4)
    samples.append(measure_start_ms(args.target, component))

  payload = {
    "benchmark": "home_start_ms",
    "component": component,
    "samples": samples,
    "mean": statistics.mean(samples),
  }

  if args.json:
    print(json.dumps(payload, indent=2))
  else:
    print(f"component={component}")
    print(f"samples={samples}")
    print(f"mean={payload['mean']:.1f}ms")
  return 0


if __name__ == "__main__":
  try:
    raise SystemExit(main())
  except Exception as exc:  # noqa: BLE001
    print(f"error: {exc}", file=sys.stderr)
    raise SystemExit(1)