#!/usr/bin/env python3
"""Sample MemAvailable from /proc/meminfo."""

from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
import time

from stats import median, p95


def _adb(target: str, command: str) -> str:
  proc = subprocess.run(
    ["adb", "-s", target, "shell", command],
    capture_output=True,
    text=True,
    check=False,
  )
  if proc.returncode != 0:
    raise RuntimeError((proc.stderr or proc.stdout or "adb error").strip())
  return (proc.stdout or "").strip()


def memavailable_kb(meminfo: str) -> float:
  for line in meminfo.splitlines():
    if line.startswith("MemAvailable:"):
      m = re.search(r"(\d+)", line)
      if m:
        return float(m.group(1))
  raise RuntimeError("MemAvailable not found")


def main() -> int:
  parser = argparse.ArgumentParser(description="Memory availability benchmark")
  parser.add_argument("target", help="ADB host:port")
  parser.add_argument("--samples", type=int, default=5)
  parser.add_argument("--interval", type=float, default=1.0)
  parser.add_argument("--json", action="store_true")
  args = parser.parse_args()

  values: list[float] = []
  for i in range(args.samples):
    if i:
      time.sleep(args.interval)
    values.append(memavailable_kb(_adb(args.target, "cat /proc/meminfo")))

  payload = {
    "benchmark": "mem_available_kb",
    "samples_kb": values,
    "median_kb": median(values),
    "p95_kb": p95(values),
    "mean_kb": statistics.mean(values),
  }

  if args.json:
    print(json.dumps(payload, indent=2))
  else:
    print(f"median_kb={payload['median_kb']:.0f} p95_kb={payload['p95_kb']:.0f}")
  return 0


if __name__ == "__main__":
  try:
    raise SystemExit(main())
  except Exception as exc:  # noqa: BLE001
    print(f"error: {exc}", file=sys.stderr)
    raise SystemExit(1)