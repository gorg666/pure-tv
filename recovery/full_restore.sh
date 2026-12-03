#!/usr/bin/env bash
# Full rollback helper: re-enable snapshot packages, print HOME resolver, optional home reset.
set -euo pipefail

TARGET="${1:-${PURETV_TARGET:-}}"
SNAPSHOT="${2:-}"
HOME_COMPONENT="${3:-}"

if [[ -z "${TARGET}" || -z "${SNAPSHOT}" ]]; then
  echo "usage: full_restore.sh host:port snapshot.json [home.component/Activity]" >&2
  exit 1
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "${ROOT}/recovery/restore_snapshot.py" "${TARGET}" "${SNAPSHOT}"
"${ROOT}/recovery/restore_home.sh" "${TARGET}" "${HOME_COMPONENT}"
echo "Run: python3 -m puretv.cli ${TARGET} health"