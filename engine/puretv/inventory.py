"""Installed package inventory helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from puretv.adb import AdbClient


@dataclass
class PackageInventory:
  enabled: list[str]
  disabled: list[str]

  @property
  def total(self) -> int:
    return len(self.enabled) + len(self.disabled)

  def as_dict(self) -> dict[str, Any]:
    return {
      "enabled_count": len(self.enabled),
      "disabled_count": len(self.disabled),
      "enabled": list(self.enabled),
      "disabled": list(self.disabled),
    }


def collect_inventory(client: AdbClient) -> PackageInventory:
  client.ensure_online()
  enabled = client.pm_list_packages(disabled=False)
  disabled = client.pm_list_packages(disabled=True)
  return PackageInventory(enabled=enabled, disabled=disabled)
