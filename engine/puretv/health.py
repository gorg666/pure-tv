"""Post-change sanity checks over ADB."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from puretv.adb import AdbClient, AdbError


@dataclass
class HealthReport:
  ok: bool
  checks: list[dict[str, Any]] = field(default_factory=list)

  def as_dict(self) -> dict[str, Any]:
    return {"ok": self.ok, "checks": list(self.checks)}


def _parse_memavailable_kb(meminfo: str) -> int | None:
  for line in meminfo.splitlines():
    if line.startswith("MemAvailable:"):
      m = re.search(r"(\d+)", line)
      if m:
        return int(m.group(1))
  return None


def run_healthcheck(client: AdbClient, *, protected: list[str] | None = None) -> HealthReport:
  client.ensure_online()
  checks: list[dict[str, Any]] = []
  overall = True

  try:
    boot = client.getprop("sys.boot_completed")
    boot_ok = boot.strip() == "1"
    checks.append({"name": "boot_completed", "ok": boot_ok, "value": boot})
    overall &= boot_ok
  except AdbError as exc:
    checks.append({"name": "boot_completed", "ok": False, "error": str(exc)})
    overall = False

  try:
    cmd = (
      "cmd package resolve-activity --brief "
      "-a android.intent.action.MAIN -c android.intent.category.HOME"
    )
    home = client.shell(cmd)
    checks.append({"name": "home_resolver", "ok": bool(home), "value": home[:200]})
    overall &= bool(home)
  except AdbError as exc:
    checks.append({"name": "home_resolver", "ok": False, "error": str(exc)})
    overall = False

  try:
    mem = client.shell("cat /proc/meminfo")
    avail = _parse_memavailable_kb(mem)
    mem_ok = avail is not None and avail > 50_000
    checks.append({"name": "mem_available_kb", "ok": mem_ok, "value": avail})
    overall &= mem_ok
  except AdbError as exc:
    checks.append({"name": "mem_available_kb", "ok": False, "error": str(exc)})
    overall = False

  for pkg in protected or []:
    try:
      enabled = client.package_enabled(pkg)
      checks.append({"name": f"protected:{pkg}", "ok": enabled, "enabled": enabled})
      overall &= enabled
    except AdbError as exc:
      checks.append({"name": f"protected:{pkg}", "ok": False, "error": str(exc)})
      overall = False

  return HealthReport(ok=overall, checks=checks)
