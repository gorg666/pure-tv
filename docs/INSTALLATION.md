# Installation

## Requirements

- Python **3.10+**
- Android **platform-tools** (`adb` on PATH)
- Network ADB to the TV (`Settings → Device preferences → About → Build` → enable developer options / wireless debugging)
- PyYAML (`pip install -e "./engine[dev]"`)

## Quick start

```bash
cd pure-tv
pip install -e "./engine[dev]"
export PURETV_TARGET="HOST:5555"
python3 -m puretv.cli "$PURETV_TARGET" discover
python3 -m puretv.cli "$PURETV_TARGET" dry-run --profile profiles/sony/bravia-vh2-pa.yaml --mode safe
```

Preview before changing anything. To apply:

```bash
python3 -m puretv.cli "$PURETV_TARGET" apply \
  --profile profiles/sony/bravia-vh2-pa.yaml \
  --mode safe \
  --yes \
  --snapshot backups/snapshot.json
```

## Installer script

```bash
chmod +x installer/puretv-install.sh
./installer/puretv-install.sh --target HOST:5555
```

Optional flags: `--profile`, `--apply safe|extreme|all`, `--apk /path/to/launcher.apk`.

### Windows

`installer/puretv-install.ps1` mirrors the bash flow but is **untested** — please report issues.

## Environment variables

| Variable | Purpose |
|----------|---------|
| `PURETV_TARGET` | Default ADB `host:port` |
| `PURETV_ADB` | Override adb binary path |
| `PURETV_PROFILES` | Override profiles directory |

## Launcher APK

Sideload your launcher build, then set HOME:

```bash
adb -s HOST:5555 install -r launcher.apk
adb -s HOST:5555 shell cmd package set-home-activity com.example.puretv/.MainActivity
```

Replace the component with your manifest activity.