# Pure TV

**Less bloat. More speed.**

An independent, lightweight Smart TV optimization toolkit with a native launcher, device-specific debloating, measurable performance improvements and reversible system changes.

![Pure TV social](assets/branding/social-preview.svg)

## Features

- **Pure TV Launcher** (`io.github.gorg666.puretv`) — native Android TV HOME, D-pad navigation, favorites, reorder, HDMI inputs, system shortcuts, EN/RU, disk icon cache, no idle redraw loop, no ads/analytics/network requirement
- **Engine** — ADB discover, inventory, dry-run / apply disable plans, healthcheck
- **Recovery** — configuration snapshots and staged rollback
- **Profiles** — verified Sony BRAVIA VH2; other OEMs marked planned/experimental
- **Benchmarks** — RAM/PSS, HOME, cold/warm starts, median/p95, JSON/HTML export

## Screenshot

![Pure TV HOME on Sony VH2](assets/screenshots/home-vh2.png)

## Quick Start

1. Enable **Network debugging / ADB** on the TV (same LAN).
2. Install the launcher APK from [Releases](https://github.com/gorg666/pure-tv/releases).
3. Set Pure TV as the Home app when prompted (or via `cmd package set-home-activity`).
4. Optional: run the installer / engine with a device profile (dry-run first).

```bash
# Engine (macOS / Linux)
python3 -m pip install -e "./engine[dev]"
export PURETV_TARGET="TV_IP:5555"
python3 -m puretv.cli "$PURETV_TARGET" discover
python3 -m puretv.cli "$PURETV_TARGET" dry-run --profile profiles/sony/bravia-vh2-pa.yaml
./installer/puretv-install.sh
```

Windows installer script is provided as **untested**.

## Supported devices

| Device | Status |
|--------|--------|
| Sony KD-75X86J · BRAVIA_VH2_PA · MT5895 · Android 12 | **Verified** |
| Other Sony BRAVIA | Experimental |
| Yandex YaOS, Xiaomi, TCL, Hisense, Philips | Planned |
| Generic Android TV / Google TV | Planned |

Profiles are **not** auto-applied across OEMs.

## Measured results

### Prior experimental stack on KD-75X86J (orientation)

| Metric | Before | After |
|--------|--------|-------|
| HOME | ~210 ms | ~58 ms |
| Launcher PSS | ~107 MB | ~28 MB |
| MemAvailable | ~758 MB | ~1300 MB |
| Storage free | ~5.7% | ~33% |
| Idle frames / 15 s | — | 0 |

### Pure TV v0.1.0 acceptance (independent APK, short bench)

| Metric | Result |
|--------|--------|
| HOME warm median / p95 | **86.5 / 88 ms** |
| HOME cold median | ~628 ms |
| Launcher PSS | ~31 MB |
| MemAvailable | ~1.35 GB |
| Idle frames / 15 s | **0** |
| YouTube cold / warm | ~541 / ~338 ms |

Full numbers: [`benchmarks/results/acceptance-0.1.0.json`](benchmarks/results/acceptance-0.1.0.json).  
A multi-hour endurance run was **aborted early** and is **not** claimed as a completed 6-hour pass.

## Installation & recovery

- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/RECOVERY.md](docs/RECOVERY.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## Repository layout

```
launcher/    Android TV launcher (Kotlin)
engine/      Python optimization engine
recovery/    Restore tools
profiles/    Device profiles
benchmarks/  Measurement tools
installer/   Setup scripts
docs/        Documentation
assets/      Branding & screenshots
```

## Known limitations

- First release focuses on Sony VH2; other profiles are stubs.
- Debloat can break OEM features — always dry-run and keep recovery snapshots.
- No root / no custom firmware required or supported.
- Signing keystore is **not** published; release APKs are signed artifacts only.

## Roadmap

See [ROADMAP.md](ROADMAP.md).

## License

MIT © 2026 gorg666 — see [LICENSE](LICENSE).
