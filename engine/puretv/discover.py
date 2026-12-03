"""Read device properties and infer TV platform flavor."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from puretv.adb import AdbClient

PROP_KEYS = [
  "ro.product.manufacturer",
  "ro.product.brand",
  "ro.product.model",
  "ro.product.device",
  "ro.product.name",
  "ro.build.version.release",
  "ro.build.version.sdk",
  "ro.build.fingerprint",
  "ro.board.platform",
  "ro.boot.product.hardware.sku",
  "ro.com.google.clientidbase",
]

PLATFORM_GOOGLE_TV = "google_tv"
PLATFORM_ANDROID_TV = "android_tv"
PLATFORM_SONY_BRAVIA = "sony_bravia"
PLATFORM_YANDEX = "yandex_yaos"
PLATFORM_XIAOMI = "xiaomi_tv"
PLATFORM_TCL = "tcl_tv"
PLATFORM_HISENSE = "hisense_tv"
PLATFORM_PHILIPS = "philips_tv"
PLATFORM_UNKNOWN = "unknown"


@dataclass
class DeviceFacts:
  serial: str
  props: dict[str, str] = field(default_factory=dict)
  platform: str = PLATFORM_UNKNOWN
  profile_hints: list[str] = field(default_factory=list)
  notes: list[str] = field(default_factory=list)

  def as_dict(self) -> dict[str, Any]:
    return {
      "serial": self.serial,
      "props": dict(self.props),
      "platform": self.platform,
      "profile_hints": list(self.profile_hints),
      "notes": list(self.notes),
    }


def _lower(props: dict[str, str], key: str) -> str:
  return props.get(key, "").strip().lower()


def detect_platform(props: dict[str, str]) -> tuple[str, list[str]]:
  hints: list[str] = []
  manufacturer = _lower(props, "ro.product.manufacturer")
  model = _lower(props, "ro.product.model")
  device = _lower(props, "ro.product.device")
  name = _lower(props, "ro.product.name")
  fingerprint = _lower(props, "ro.build.fingerprint")

  if manufacturer == "sony" or "bravia" in model or "bravia" in device:
    hints.append("profiles/sony/bravia-generic.yaml")
    if "vh2" in device or "vh2" in name or "vh2" in fingerprint:
      hints.append("profiles/sony/bravia-vh2-pa.yaml")
    return PLATFORM_SONY_BRAVIA, hints

  if "yandex" in manufacturer or "yaos" in fingerprint:
    hints.append("profiles/yandex-yaos.yaml")
    return PLATFORM_YANDEX, hints

  if manufacturer in ("xiaomi", "poco", "redmi") or "mitv" in model:
    hints.append("profiles/xiaomi.yaml")
    return PLATFORM_XIAOMI, hints

  if "tcl" in manufacturer or "tcl" in model:
    hints.append("profiles/tcl.yaml")
    return PLATFORM_TCL, hints

  if "hisense" in manufacturer or "vidaa" in fingerprint:
    hints.append("profiles/hisense.yaml")
    return PLATFORM_HISENSE, hints

  if "philips" in manufacturer or "tpv" in manufacturer:
    hints.append("profiles/philips.yaml")
    return PLATFORM_PHILIPS, hints

  client_id = props.get("ro.com.google.clientidbase", "")
  if client_id.startswith("android-google"):
    hints.append("profiles/generic-google-tv.yaml")
    return PLATFORM_GOOGLE_TV, hints

  hints.append("profiles/generic-android-tv.yaml")
  if "google" in fingerprint and "atv" in fingerprint:
    return PLATFORM_ANDROID_TV, hints

  return PLATFORM_UNKNOWN, hints


def discover(client: AdbClient) -> DeviceFacts:
  client.ensure_online()
  props = client.getprops(PROP_KEYS)
  platform, hints = detect_platform(props)
  facts = DeviceFacts(serial=client.target.serial, props=props, platform=platform)
  facts.profile_hints = hints
  sku = props.get("ro.boot.product.hardware.sku", "").strip()
  if sku:
    facts.notes.append(f"Retail SKU property: {sku}")
  return facts
