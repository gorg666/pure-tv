# Changelog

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
