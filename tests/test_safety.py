import pytest

from puretv.safety import (
  FORBIDDEN_SHELL_PATTERNS,
  SafetyError,
  assert_shell_safe,
  clear_cache_only,
)


def test_disable_user_allowed():
  assert_shell_safe("pm disable-user --user 0 com.example.bloat")


def test_cache_only_pattern_not_forbidden():
  # Guard: cache-only must not match the data-clear ban list.
  cmd = "pm clear --cache-only --user 0 com.example.app"
  for pat in FORBIDDEN_SHELL_PATTERNS:
    assert not pat.search(cmd), pat.pattern


def test_pm_clear_data_blocked():
  with pytest.raises(SafetyError):
    assert_shell_safe("pm clear --user 0 ru.kinopoisk.tv")


def test_pm_uninstall_blocked():
  with pytest.raises(SafetyError):
    assert_shell_safe("pm uninstall --user 0 com.example.app")


def test_uninstall_system_updates_blocked():
  with pytest.raises(SafetyError):
    assert_shell_safe("cmd package uninstall-system-updates com.android.vending")


def test_gms_clear_blocked():
  with pytest.raises(SafetyError):
    assert_shell_safe("pm clear com.google.android.gms")


def test_rm_data_blocked():
  with pytest.raises(SafetyError):
    assert_shell_safe("rm -rf /data/data/ru.kinopoisk.tv")


def test_account_cmd_blocked():
  with pytest.raises(SafetyError):
    assert_shell_safe("cmd account remove com.google")


class _FakeAdb:
  def shell(self, command: str, *, timeout: int = 120) -> str:
    from puretv.safety import assert_shell_safe

    assert_shell_safe(command)
    return "Success"


def test_clear_cache_requires_consent():
  with pytest.raises(SafetyError):
    clear_cache_only(_FakeAdb(), "com.example.app")  # type: ignore[arg-type]


def test_clear_cache_with_consent():
  result = clear_cache_only(
    _FakeAdb(),  # type: ignore[arg-type]
    "com.example.app",
    i_understand_this_only_clears_cache=True,
  )
  assert result.ok


def test_clear_cache_refuses_gms():
  with pytest.raises(SafetyError):
    clear_cache_only(
      _FakeAdb(),  # type: ignore[arg-type]
      "com.google.android.gms",
      i_understand_this_only_clears_cache=True,
    )
