# DEXP / HKC lakeside profiles

These profiles are **device-family specific**. They are not derived from Sony BRAVIA VH2.

| Profile | Status | Notes |
|---------|--------|-------|
| `hkc-lakeside-m7332.yaml` | verified_remote | MediaTek m7332 · `lakeside` · HKC_4K_GTV_PA (DEXP retail siblings exist) |
| `generic.yaml` | experimental | Placeholder until props match a known family |

## Engineering notes

1. Inventory on-device before apply — Android 11 and Android 14 lakeside builds share ODM identity but differ in package sets.
2. Match `detection` props **and** prefer fingerprint prefix `HKC/HKC_4K_GTV_PA/lakeside:` before applying disable lists.
3. Bootloader is typically locked; treat firmware/root as research until remote recovery is proven.
4. Preserve `com.hkc.globalkey` and MediaTek TV input / Live TV packages.
5. Launcher replacement is optional. Prefer measured improvement over installing Pure TV Launcher by default.
6. Never publish VPN configs, ADB keys, or LAN addresses into this repository.
