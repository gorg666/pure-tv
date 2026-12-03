#!/usr/bin/env bash
# Pure TV interactive installer (macOS / Linux)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENGINE="${ROOT}/engine"
TARGET="${PURETV_TARGET:-}"
PROFILE=""
APK=""
APPLY_MODE=""

usage() {
  cat <<'EOF'
usage: puretv-install.sh [options]

  --target HOST:PORT   ADB over TCP (or set PURETV_TARGET)
  --profile PATH       Profile YAML (default: auto from discover)
  --apk PATH           Optional launcher APK to sideload
  --apply MODE         safe|extreme|all (runs dry-run first, then prompts)
  -h                   Help

Requires: adb, python3, PyYAML (pip install -e engine/.[dev])
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="$2"; shift 2 ;;
    --profile) PROFILE="$2"; shift 2 ;;
    --apk) APK="$2"; shift 2 ;;
    --apply) APPLY_MODE="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown arg: $1" >&2; usage; exit 1 ;;
  esac
done

if ! command -v adb >/dev/null 2>&1; then
  echo "adb not found. Install Android platform-tools." >&2
  exit 1
fi

if [[ -z "${TARGET}" ]]; then
  read -r -p "ADB target host:port: " TARGET
fi

export PYTHONPATH="${ENGINE}:${PYTHONPATH:-}"
DISCOVER_JSON="$(python3 -m puretv.cli "${TARGET}" discover --json)"
echo "${DISCOVER_JSON}" | python3 -c "import json,sys; d=json.load(sys.stdin); print('platform=', d.get('platform')); [print(' hint', h) for h in d.get('profile_hints',[])]"

if [[ -z "${PROFILE}" ]]; then
  DEFAULT_HINT="$(echo "${DISCOVER_JSON}" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('profile_hints',[''])[0])")"
  if [[ -n "${DEFAULT_HINT}" && -f "${ROOT}/${DEFAULT_HINT}" ]]; then
    PROFILE="${ROOT}/${DEFAULT_HINT}"
    echo "Using profile ${PROFILE}"
  else
    read -r -p "Profile path: " PROFILE
  fi
fi

echo "--- Profile summary ---"
python3 -c "
from puretv.profile_loader import load_profile
p = load_profile('${PROFILE}')
print('id', p.id, 'status', p.status)
print('safe', len(p.disable_safe), 'extreme', len(p.disable_extreme), 'protected', len(p.protected))
"

if [[ -n "${APPLY_MODE}" ]]; then
  SNAP="${ROOT}/backups/snapshot-$(date +%Y%m%dT%H%M%S).json"
  mkdir -p "${ROOT}/backups"
  python3 -m puretv.cli "${TARGET}" dry-run --profile "${PROFILE}" --mode "${APPLY_MODE}"
  read -r -p "Apply mode ${APPLY_MODE}? [y/N] " CONFIRM
  if [[ "${CONFIRM}" == "y" || "${CONFIRM}" == "Y" ]]; then
    python3 -m puretv.cli "${TARGET}" apply --profile "${PROFILE}" --mode "${APPLY_MODE}" --yes --snapshot "${SNAP}"
  fi
fi

if [[ -n "${APK}" ]]; then
  adb -s "${TARGET}" install -r "${APK}"
  echo "APK installed. Set default HOME in Android settings or:"
  echo "  adb shell cmd package set-home-activity <component>"
fi

echo "--- Short memory bench (3 samples) ---"
python3 "${ROOT}/benchmarks/bench_mem.py" "${TARGET}" --samples 3 || true

echo "Done. See docs/RECOVERY.md for rollback."