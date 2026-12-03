#!/usr/bin/env bash
# Roll back staged disables: enable every package listed in snapshot packages_disabled.
set -euo pipefail

TARGET="${1:-${PURETV_TARGET:-}}"
SNAPSHOT="${2:-}"

if [[ -z "${TARGET}" || -z "${SNAPSHOT}" ]]; then
  echo "usage: rollback_stages.sh host:port snapshot.json" >&2
  exit 1
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "${ROOT}/recovery/restore_snapshot.py" "${TARGET}" "${SNAPSHOT}"