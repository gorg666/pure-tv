"""ADB access over TCP (host:port) via the platform-tools binary."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from typing import Sequence

ADB_ENV = "PURETV_ADB"
DEFAULT_TIMEOUT = 120


class AdbError(RuntimeError):
  pass


@dataclass(frozen=True)
class AdbTarget:
  host: str
  port: int = 5555

  @classmethod
  def parse(cls, value: str) -> "AdbTarget":
    value = value.strip()
    if ":" not in value:
      raise ValueError(f"Expected host:port, got {value!r}")
    host, port_s = value.rsplit(":", 1)
    return cls(host=host, port=int(port_s))

  @property
  def serial(self) -> str:
    return f"{self.host}:{self.port}"


def resolve_adb_binary() -> str:
  override = os.environ.get(ADB_ENV)
  if override:
    return override
  found = shutil.which("adb")
  if not found:
    raise AdbError(
      "adb not found on PATH. Install Android platform-tools or set PURETV_ADB."
    )
  return found


def _run(
  adb: str,
  args: Sequence[str],
  *,
  timeout: int = DEFAULT_TIMEOUT,
  check: bool = True,
) -> subprocess.CompletedProcess[str]:
  try:
    proc = subprocess.run(
      [adb, *args],
      capture_output=True,
      text=True,
      timeout=timeout,
      check=False,
    )
  except subprocess.TimeoutExpired as exc:
    raise AdbError(f"adb timed out: {' '.join(args)}") from exc
  if check and proc.returncode != 0:
    detail = (proc.stderr or proc.stdout or "").strip()
    raise AdbError(f"adb failed ({proc.returncode}): {' '.join(args)}\n{detail}")
  return proc


class AdbClient:
  def __init__(self, target: AdbTarget | str, *, adb: str | None = None):
    self.target = target if isinstance(target, AdbTarget) else AdbTarget.parse(target)
    self.adb = adb or resolve_adb_binary()

  def _base(self, *extra: str) -> list[str]:
    return ["-s", self.target.serial, *extra]

  def connect(self) -> str:
    proc = _run(self.adb, ["connect", self.target.serial], check=False)
    out = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode != 0 and "connected" not in out.lower():
      raise AdbError(f"connect failed: {out.strip()}")
    return out.strip()

  def devices(self) -> list[tuple[str, str]]:
    proc = _run(self.adb, ["devices"])
    lines = (proc.stdout or "").splitlines()[1:]
    rows: list[tuple[str, str]] = []
    for line in lines:
      parts = line.split()
      if len(parts) >= 2:
        rows.append((parts[0], parts[1]))
    return rows

  def ensure_online(self) -> None:
    self.connect()
    state = {s: st for s, st in self.devices()}.get(self.target.serial)
    if state != "device":
      raise AdbError(f"device {self.target.serial} not ready (state={state!r})")

  def shell(self, command: str, *, timeout: int = DEFAULT_TIMEOUT) -> str:
    # Import locally to avoid circular imports at module load.
    from puretv.safety import assert_shell_safe

    assert_shell_safe(command)
    proc = _run(self.adb, self._base("shell", command), timeout=timeout)
    return (proc.stdout or "").strip()

  def getprop(self, key: str) -> str:
    raw = self.shell(f"getprop {key}")
    return raw.strip()

  def getprops(self, keys: Sequence[str]) -> dict[str, str]:
    return {k: self.getprop(k) for k in keys}

  def pm_list_packages(self, *, disabled: bool = False) -> list[str]:
    flag = " -d" if disabled else ""
    out = self.shell(f"pm list packages{flag}")
    pkgs: list[str] = []
    for line in out.splitlines():
      line = line.strip()
      if line.startswith("package:"):
        pkgs.append(line.split(":", 1)[1].strip())
    return sorted(pkgs)

  def pm_disable_user(self, package: str) -> str:
    return self.shell(f"pm disable-user --user 0 {package}")

  def pm_enable(self, package: str) -> str:
    return self.shell(f"pm enable {package}")

  def pm_path(self, package: str) -> str | None:
    out = self.shell(f"pm path {package}")
    m = re.search(r"package:(\S+)", out)
    return m.group(1) if m else None

  def package_enabled(self, package: str) -> bool:
    out = self.shell(f"pm list packages -e {package}")
    return f"package:{package}" in out

  def package_disabled(self, package: str) -> bool:
    out = self.shell(f"pm list packages -d {package}")
    return f"package:{package}" in out
