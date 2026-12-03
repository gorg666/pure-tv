# Changelog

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
