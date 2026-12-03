#!/usr/bin/env bash
# Reset the default HOME activity via ADB (does not install launchers).
set -euo pipefail

TARGET="${1:-${PURETV_TARGET:-}}"
HOME_COMPONENT="${2:-}"

if [[ -z "${TARGET}" ]]; then
  echo "usage: restore_home.sh host:port [component]" >&2
  exit 1
fi

if [[ -n "${HOME_COMPONENT}" ]]; then
  adb -s "${TARGET}" shell cmd package set-home-activity "${HOME_COMPONENT}"
  echo "HOME set to ${HOME_COMPONENT}"
else
  echo "Resolve current HOME candidates:"
  adb -s "${TARGET}" shell cmd package resolve-activity --brief \
    -a android.intent.action.MAIN -c android.intent.category.HOME
fi