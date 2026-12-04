# Changelog

## v0.3.2 — 2026-12-04

**User Data Protection & Sony Compatibility**

- Engine hard-blocks `pm clear` (data), uninstall, uninstall-system-updates, account commands via `AdbClient.shell`
- Opt-in cache-only clear API with explicit consent; GMS/Play refused
- Tests: `tests/test_safety.py`
- Sony VH2 revalidated with visibility fixes from 0.3.1 (`install -r`)

## v0.3.1 — 2026-12-03

**Critical hotfix — app visibility on Android 11**

- Declare manifest `<queries>` for `MAIN` + `LEANBACK_LAUNCHER` / `LAUNCHER`
- Add `QUERY_ALL_PACKAGES` for OEM Android 11 launchers (HKC lakeside)
- Do not filter on `ActivityInfo.exported` (API 31+ field; false on API 30 hid user apps)
- Expand nested app grids so the full list is reachable via D-pad / scroll
- Reload app list on resume and on package add/remove/change
- Prefer leanback launch intents; apps section above inputs

Verified on DEXP lakeside: YouTube, Twitch, v2RayTun and other sideloaded apps visible and launchable.

## v0.3.0 — 2026-12-03

**Pure TV v0.3.0 — Lite (m7332 / &lt;2 GB)**

- Pure TV Lite launcher path: drop AppCompat/ConstraintLayout, R8 minify+shrink, lazy icons, RGB_565/WEBP ≤96px cache, resume reload debounce
- DEXP lakeside profile updated from Ultimate 14 (Google-B: Katniss/softmedia/dreams off; GMS kept)
- Freezer documented: setting can be enabled but AM `use_freezer` stayed false on RTM9.241015.166 after reboot
- Acceptance: `benchmarks/results/acceptance-0.3.0-dexp-lakeside.json`

Settled DEXP remote (20×, VPN RTT excluded): HOME warm median **70 ms**, cold **414 ms**, launcher PSS **~20.3 MB**, MemAvailable ~900–1010 MB, APK ~388 KB.

## v0.2.0 — 2026-12-03

**Pure TV v0.2.0 — DEXP / HKC lakeside**

- Verified remote profile for HKC lakeside / MediaTek m7332 / `HKC_4K_GTV_PA` (DEXP retail siblings)
- Detection gates on `ro.product.device=lakeside`, `ro.board.platform=m7332`, HKC manufacturer + fingerprint prefix
- On-device launcher shootout: Pure TV chosen over FLauncher for RAM + cold start on 1.7 GB sets (FLauncher remains recovery HOME)
- Engine/profile status `verified_remote`; storage/GMS/Katniss/ART/freezer/zRAM notes from Android 11 measurement
- Acceptance JSON: `benchmarks/results/acceptance-0.2.0-dexp-lakeside.json`
- Does **not** auto-apply to all DEXP units — match props/fingerprint first

Acceptance highlights (DEXP remote, on-device `am start -W`, VPN RTT excluded): HOME warm median ~116 ms (post-YT ~84.5 ms), cold ~486 ms, launcher PSS ~37 MB, `/data` ~24% free, MemAvailable ~680–900 MB.

## v0.1.0 — 2026-12-03

**Pure TV v0.1.0 — Public Preview**

- Independent native Android TV launcher (`io.github.gorg666.puretv`)
- Python engine: discover, inventory, dry-run, apply, healthcheck
- Recovery: snapshots, HOME restore, staged rollback
- Verified profile: Sony KD-75X86J / BRAVIA_VH2_PA; other OEMs planned/experimental
- Benchmarks with median/p95 + acceptance JSON on VH2
- Installer scripts (macOS/Linux; Windows untested)
- CI build + release APK artifacts
- Docs EN/RU, MIT license

Acceptance highlights (short bench, not a 6h endurance claim): HOME warm median ~86.5 ms, PSS ~31 MB, idle frames 0 / 15 s.
