"""Load and validate debloat profiles (YAML/JSON)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

VALID_STATUS = {"verified", "experimental", "planned"}


class ProfileError(ValueError):
  pass


@dataclass
class TvProfile:
  id: str
  status: str
  manufacturer: str = ""
  model_series: str = ""
  disable_safe: list[str] = field(default_factory=list)
  disable_extreme: list[str] = field(default_factory=list)
  protected: list[str] = field(default_factory=list)
  notes: list[str] = field(default_factory=list)
  raw: dict[str, Any] = field(default_factory=dict)

  def all_disable_candidates(self) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for pkg in [*self.disable_safe, *self.disable_extreme]:
      if pkg not in seen:
        seen.add(pkg)
        out.append(pkg)
    return out


def _read_data(path: Path) -> dict[str, Any]:
  text = path.read_text(encoding="utf-8")
  if path.suffix.lower() in {".yaml", ".yml"}:
    data = yaml.safe_load(text)
  else:
    data = json.loads(text)
  if not isinstance(data, dict):
    raise ProfileError(f"Profile root must be a mapping: {path}")
  return data


def load_profile(path: str | Path) -> TvProfile:
  p = Path(path).expanduser().resolve()
  if not p.is_file():
    raise ProfileError(f"Profile not found: {p}")
  data = _read_data(p)

  status = str(data.get("status", "experimental")).lower()
  if status not in VALID_STATUS:
    raise ProfileError(f"Invalid status {status!r}; expected {sorted(VALID_STATUS)}")

  prof_id = data.get("id") or p.stem
  groups = data.get("disable_candidates") or {}
  safe = list(groups.get("safe") or [])
  extreme = list(groups.get("extreme") or [])
  protected = list(data.get("protected_packages") or [])

  for label, items in ("safe", safe), ("extreme", extreme):
    for pkg in items:
      if not isinstance(pkg, str) or not pkg.strip() or " " in pkg:
        raise ProfileError(f"Invalid package in {label}: {pkg!r}")

  overlap = set(safe) & set(extreme)
  if overlap:
    raise ProfileError(f"Package appears in both safe and extreme: {sorted(overlap)}")

  prot_set = set(protected)
  for pkg in safe + extreme:
    if pkg in prot_set:
      raise ProfileError(f"Protected package listed for disable: {pkg}")

  return TvProfile(
    id=str(prof_id),
    status=status,
    manufacturer=str(data.get("manufacturer", "")),
    model_series=str(data.get("model_series", "")),
    disable_safe=safe,
    disable_extreme=extreme,
    protected=protected,
    notes=[str(n) for n in (data.get("notes") or [])],
    raw=data,
  )


def default_profiles_root() -> Path:
  env = __import__("os").environ.get("PURETV_PROFILES")
  if env:
    return Path(env).expanduser()
  # engine/puretv -> repo profiles/
  return Path(__file__).resolve().parents[2] / "profiles"
