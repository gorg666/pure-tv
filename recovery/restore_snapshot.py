#!/usr/bin/env python3
"""Re-enable packages recorded in an optimization snapshot JSON."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_ENGINE = Path(__file__).resolve().parents[1] / "engine"
if _ENGINE.is_dir():
  sys.path.insert(0, str(_ENGINE))

from puretv.adb import AdbClient, AdbError
from puretv.optimize import Snapshot


def restore_packages(target: str, snapshot_path: Path, *, dry_run: bool) -> int:
  data = json.loads(snapshot_path.read_text(encoding="utf-8"))
  snapshot = Snapshot.from_dict(data)
  client = AdbClient(target)
  client.ensure_online()

  to_enable = list(snapshot.packages_disabled)
  if not to_enable and snapshot.disabled_before:
    print("No packages_disabled list; nothing to roll back.", file=sys.stderr)
    return 1

  print(f"serial={client.target.serial} profile={snapshot.profile_id} count={len(to_enable)}")
  for pkg in to_enable:
    if dry_run:
      print(f"enable {pkg}")
      continue
    try:
      out = client.pm_enable(pkg)
      print(f"OK {pkg}: {out[:80]}")
    except AdbError as exc:
      print(f"FAIL {pkg}: {exc}", file=sys.stderr)

  return 0


def main() -> int:
  parser = argparse.ArgumentParser(description="Restore packages from snapshot")
  parser.add_argument("target", help="ADB host:port")
  parser.add_argument("snapshot", type=Path)
  parser.add_argument("--dry-run", action="store_true")
  args = parser.parse_args()
  return restore_packages(args.target, args.snapshot, dry_run=args.dry_run)


if __name__ == "__main__":
  raise SystemExit(main())