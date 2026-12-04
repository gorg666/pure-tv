"""Hard guardrails: never wipe user data / accounts without explicit consent.

The Pure TV engine's apply path only runs `pm disable-user`. This module
centralizes forbidden shell patterns and the opt-in cache-only clear API so
scripts and future commands cannot accidentally destroy settings or logins.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from puretv.adb import AdbClient, AdbError

# Operations that must never run through the engine without a dedicated,
# explicitly consented API. Patterns match shell command strings.
FORBIDDEN_SHELL_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
  re.compile(p, re.IGNORECASE)
  for p in (
    r"\bpm\s+clear\b(?!\s+--cache-only)",
    r"\bpm\s+uninstall\b",
    r"\buninstall-system-updates\b",
    r"\bpm\s+hide\b",
    r"\brm\s+-rf?\s+/data/(data|user)",
    r"\bcmd\s+account\b",
    r"\bcontent\s+delete\b.*accounts",
    r"\bpm\s+clear\b.*\bcom\.google\.android\.gms\b",
    r"\bpm\s+clear\b.*\bcom\.android\.vending\b",
  )
)

PROTECTED_FROM_DATA_CLEAR: frozenset[str] = frozenset(
  {
    "com.google.android.gms",
    "com.google.android.gsf",
    "com.android.vending",
    "com.google.android.gsf.login",
  }
)


class SafetyError(AdbError):
  """Raised when a command would violate user-data policy."""


def assert_shell_safe(command: str) -> None:
  """Reject shell strings that clear data, uninstall, or touch accounts."""
  compact = " ".join(command.split())
  for pat in FORBIDDEN_SHELL_PATTERNS:
    if pat.search(compact):
      raise SafetyError(
        f"blocked unsafe shell (user-data policy): {compact[:160]}"
      )


@dataclass(frozen=True)
class CacheClearResult:
  package: str
  ok: bool
  detail: str


def clear_cache_only(
  client: AdbClient,
  package: str,
  *,
  i_understand_this_only_clears_cache: bool = False,
) -> CacheClearResult:
  """
  Clear *cache* for one package. Requires explicit consent flag.

  Never clears application data, accounts, or GMS/Play Store packages.
  """
  if not i_understand_this_only_clears_cache:
    raise SafetyError(
      "cache clear refused: pass i_understand_this_only_clears_cache=True"
    )
  if package in PROTECTED_FROM_DATA_CLEAR:
    raise SafetyError(f"refused cache clear on protected package: {package}")
  if not package or "/" in package or " " in package or ";" in package:
    raise SafetyError(f"invalid package name: {package!r}")
  try:
    out = client.shell(f"pm clear --cache-only --user 0 {package}")
    ok = "Success" in out
    return CacheClearResult(package=package, ok=ok, detail=out.strip()[:200])
  except AdbError as exc:
    return CacheClearResult(package=package, ok=False, detail=str(exc))
