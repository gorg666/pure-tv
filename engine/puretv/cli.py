"""Command-line entry for the Pure TV engine."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from puretv import __version__
from puretv.adb import AdbClient, AdbError
from puretv.discover import discover
from puretv.health import run_healthcheck
from puretv.inventory import collect_inventory
from puretv.optimize import apply, dry_run
from puretv.profile_loader import default_profiles_root, load_profile


def _print_json(data: object) -> None:
  print(json.dumps(data, indent=2, ensure_ascii=False))


def cmd_discover(args: argparse.Namespace) -> int:
  client = AdbClient(args.target)
  facts = discover(client)
  if args.json:
    _print_json(facts.as_dict())
  else:
    for key, val in facts.props.items():
      if val:
        print(f"{key}={val}")
    print(f"platform={facts.platform}")
    if facts.profile_hints:
      print("profile_hints:")
      for hint in facts.profile_hints:
        print(f"  - {hint}")
  return 0


def cmd_inventory(args: argparse.Namespace) -> int:
  client = AdbClient(args.target)
  inv = collect_inventory(client)
  if args.json:
    _print_json(inv.as_dict())
  else:
    print(f"enabled={len(inv.enabled)} disabled={len(inv.disabled)}")
    for pkg in inv.enabled if args.all else []:
      print(pkg)
  return 0


def cmd_dry_run(args: argparse.Namespace) -> int:
  client = AdbClient(args.target)
  plan = dry_run(client, args.profile, mode=args.mode)
  if args.json:
    _print_json(
      {
        "profile_id": plan.profile_id,
        "mode": plan.mode,
        "summary": plan.summary(),
        "items": [
          {"package": i.package, "action": i.action.value, "reason": i.reason}
          for i in plan.items
        ],
      }
    )
  else:
    print(plan.to_text())
  return 0


def cmd_apply(args: argparse.Namespace) -> int:
  client = AdbClient(args.target)
  snap_path = Path(args.snapshot) if args.snapshot else None
  if args.yes:
    snapshot = apply(client, args.profile, mode=args.mode, snapshot_path=snap_path)
    if args.json:
      _print_json(snapshot.to_dict())
    else:
      print(f"disabled={len(snapshot.packages_disabled)} snapshot={snap_path}")
    return 0
  plan = dry_run(client, args.profile, mode=args.mode)
  print(plan.to_text())
  print("\nRe-run with --yes to apply (optional --snapshot path).")
  return 2


def cmd_health(args: argparse.Namespace) -> int:
  client = AdbClient(args.target)
  protected: list[str] = []
  if args.profile:
    protected = load_profile(args.profile).protected
  report = run_healthcheck(client, protected=protected)
  if args.json:
    _print_json(report.as_dict())
  else:
    print("ok" if report.ok else "FAIL")
    for check in report.checks:
      status = "OK" if check.get("ok") else "FAIL"
      print(f"[{status}] {check.get('name')}")
  return 0 if report.ok else 1


def build_parser() -> argparse.ArgumentParser:
  parser = argparse.ArgumentParser(prog="puretv", description="Pure TV engine CLI")
  parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
  parser.add_argument(
    "target",
    nargs="?",
    help="ADB TCP serial host:port (default: $PURETV_TARGET)",
  )

  sub = parser.add_subparsers(dest="command", required=True)

  p_disc = sub.add_parser("discover", help="Read device properties")
  p_disc.add_argument("--json", action="store_true")
  p_disc.set_defaults(func=cmd_discover)

  p_inv = sub.add_parser("inventory", help="List installed packages")
  p_inv.add_argument("--json", action="store_true")
  p_inv.add_argument("--all", action="store_true", help="Print every enabled package")
  p_inv.set_defaults(func=cmd_inventory)

  for name in ("dry-run", "apply"):
    p = sub.add_parser(name, help=f"{'Preview' if name == 'dry-run' else 'Apply'} debloat plan")
    p.add_argument(
      "--profile",
      required=True,
      type=lambda s: _resolve_profile(s),
      help="Profile path or id under profiles/",
    )
    p.add_argument("--mode", choices=("safe", "extreme", "all"), default="safe")
    p.add_argument("--json", action="store_true")
    if name == "apply":
      p.add_argument("--yes", action="store_true", help="Confirm apply")
      p.add_argument("--snapshot", help="Write pre-change snapshot JSON")
    p.set_defaults(func=cmd_dry_run if name == "dry-run" else cmd_apply)

  p_h = sub.add_parser("health", help="Run health checks")
  p_h.add_argument("--profile", type=lambda s: _resolve_profile(s))
  p_h.add_argument("--json", action="store_true")
  p_h.set_defaults(func=cmd_health)

  return parser


def _resolve_profile(value: str) -> str:
  p = Path(value)
  if p.is_file():
    return str(p)
  root = default_profiles_root()
  for candidate in (
    root / value,
    root / f"{value}.yaml",
    root / f"{value}.yml",
  ):
    if candidate.is_file():
      return str(candidate)
  raise argparse.ArgumentTypeError(f"Profile not found: {value}")


def main(argv: list[str] | None = None) -> int:
  argv = argv if argv is not None else sys.argv[1:]
  parser = build_parser()
  args = parser.parse_args(argv)
  target = args.target or __import__("os").environ.get("PURETV_TARGET")
  if not target:
    parser.error("missing target host:port (argument or PURETV_TARGET)")
  args.target = target
  try:
    return int(args.func(args))
  except AdbError as exc:
    print(f"error: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
  raise SystemExit(main())
