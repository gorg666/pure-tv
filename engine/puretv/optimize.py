"""Plan and apply user-level package disables with guardrails."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Literal

from puretv.adb import AdbClient, AdbError
from puretv.inventory import collect_inventory
from puretv.profile_loader import TvProfile, load_profile

ApplyMode = Literal["safe", "extreme", "all"]


class PlanAction(str, Enum):
  SKIP_PROTECTED = "skip_protected"
  SKIP_MISSING = "skip_missing"
  SKIP_ALREADY_DISABLED = "skip_already_disabled"
  SKIP_DEPENDENCY = "skip_dependency"
  DISABLE = "disable"


@dataclass
class PlanItem:
  package: str
  action: PlanAction
  reason: str = ""


@dataclass
class OptimizePlan:
  profile_id: str
  mode: ApplyMode
  items: list[PlanItem] = field(default_factory=list)

  def summary(self) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in self.items:
      counts[item.action.value] = counts.get(item.action.value, 0) + 1
    return counts

  def to_text(self) -> str:
    lines = [
      f"profile={self.profile_id} mode={self.mode}",
      "action,package,reason",
    ]
    for item in self.items:
      reason = item.reason.replace(",", ";")
      lines.append(f"{item.action.value},{item.package},{reason}")
    return "\n".join(lines)


@dataclass
class Snapshot:
  version: int
  created_at: str
  serial: str
  profile_id: str
  mode: str
  disabled_before: list[str]
  enabled_before: list[str]
  packages_disabled: list[str] = field(default_factory=list)

  def to_dict(self) -> dict[str, Any]:
    return {
      "version": self.version,
      "created_at": self.created_at,
      "serial": self.serial,
      "profile_id": self.profile_id,
      "mode": self.mode,
      "disabled_before": list(self.disabled_before),
      "enabled_before": list(self.enabled_before),
      "packages_disabled": list(self.packages_disabled),
    }

  @classmethod
  def from_dict(cls, data: dict[str, Any]) -> "Snapshot":
    return cls(
      version=int(data.get("version", 1)),
      created_at=str(data.get("created_at", "")),
      serial=str(data.get("serial", "")),
      profile_id=str(data.get("profile_id", "")),
      mode=str(data.get("mode", "")),
      disabled_before=list(data.get("disabled_before") or []),
      enabled_before=list(data.get("enabled_before") or []),
      packages_disabled=list(data.get("packages_disabled") or []),
    )


def parse_plan_text(text: str) -> list[PlanItem]:
  """Parse CSV plan output (for tests and recovery previews)."""
  lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
  if not lines:
    return []
  start = 1 if lines[0].startswith("profile=") else 0
  if start < len(lines) and lines[start].lower().startswith("action,"):
    start += 1
  items: list[PlanItem] = []
  for line in lines[start:]:
    parts = line.split(",", 2)
    if len(parts) < 2:
      continue
    action_str, pkg = parts[0], parts[1]
    reason = parts[2] if len(parts) > 2 else ""
    try:
      action = PlanAction(action_str)
    except ValueError:
      continue
    items.append(PlanItem(package=pkg, action=action, reason=reason))
  return items


def _packages_for_mode(profile: TvProfile, mode: ApplyMode) -> list[str]:
  if mode == "safe":
    return list(profile.disable_safe)
  if mode == "extreme":
    return list(profile.disable_extreme)
  return profile.all_disable_candidates()


def _dependency_blockers(client: AdbClient, package: str) -> list[str]:
  """Best-effort: skip if another enabled package depends on this one."""
  try:
    out = client.shell(f"dumpsys package {package}")
  except AdbError:
    return []
  blockers: list[str] = []
  for line in out.splitlines():
    line = line.strip()
    if line.startswith("dependent packages:") or line.startswith("Dependencies:"):
      rest = line.split(":", 1)[-1].strip()
      if rest:
        blockers.extend(p.strip() for p in rest.split() if "." in p)
  return blockers


def build_plan(
  client: AdbClient,
  profile: TvProfile,
  *,
  mode: ApplyMode = "safe",
) -> OptimizePlan:
  client.ensure_online()
  inv = collect_inventory(client)
  enabled_set = set(inv.enabled)
  disabled_set = set(inv.disabled)
  protected = set(profile.protected)

  plan = OptimizePlan(profile_id=profile.id, mode=mode)
  for pkg in _packages_for_mode(profile, mode):
    if pkg in protected:
      plan.items.append(
        PlanItem(pkg, PlanAction.SKIP_PROTECTED, "listed in protected_packages")
      )
      continue
    if pkg not in enabled_set and pkg not in disabled_set:
      plan.items.append(PlanItem(pkg, PlanAction.SKIP_MISSING, "not installed"))
      continue
    if pkg in disabled_set:
      plan.items.append(
        PlanItem(pkg, PlanAction.SKIP_ALREADY_DISABLED, "already disabled")
      )
      continue
    blockers = _dependency_blockers(client, pkg)
    live_blockers = [b for b in blockers if b in enabled_set and b != pkg]
    if live_blockers:
      plan.items.append(
        PlanItem(
          pkg,
          PlanAction.SKIP_DEPENDENCY,
          f"enabled dependents: {', '.join(live_blockers[:5])}",
        )
      )
      continue
    plan.items.append(PlanItem(pkg, PlanAction.DISABLE, "pm disable-user --user 0"))

  return plan


def write_snapshot(path: Path, snapshot: Snapshot) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_text(json.dumps(snapshot.to_dict(), indent=2) + "\n", encoding="utf-8")


def apply_plan(
  client: AdbClient,
  profile: TvProfile,
  plan: OptimizePlan,
  *,
  snapshot_path: Path | None = None,
) -> Snapshot:
  """
  Apply disable actions. Does not tune background_process_limit or interpret
  null settings keys as freezer state — those are intentionally out of scope.
  """
  client.ensure_online()
  inv = collect_inventory(client)
  snapshot = Snapshot(
    version=1,
    created_at=datetime.now(timezone.utc).isoformat(),
    serial=client.target.serial,
    profile_id=profile.id,
    mode=plan.mode,
    disabled_before=list(inv.disabled),
    enabled_before=list(inv.enabled),
  )

  for item in plan.items:
    if item.action != PlanAction.DISABLE:
      continue
    try:
      client.pm_disable_user(item.package)
      snapshot.packages_disabled.append(item.package)
    except AdbError as exc:
      item.action = PlanAction.SKIP_DEPENDENCY
      item.reason = str(exc)

  if snapshot_path:
    write_snapshot(snapshot_path, snapshot)
  return snapshot


def dry_run(
  client: AdbClient,
  profile_path: str | Path,
  *,
  mode: ApplyMode = "safe",
) -> OptimizePlan:
  profile = load_profile(profile_path)
  return build_plan(client, profile, mode=mode)


def apply(
  client: AdbClient,
  profile_path: str | Path,
  *,
  mode: ApplyMode = "safe",
  snapshot_path: Path | None = None,
) -> Snapshot:
  profile = load_profile(profile_path)
  plan = build_plan(client, profile, mode=mode)
  return apply_plan(client, profile, plan, snapshot_path=snapshot_path)
