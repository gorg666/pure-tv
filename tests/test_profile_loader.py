from pathlib import Path

import pytest
from puretv.profile_loader import ProfileError, load_profile

ROOT = Path(__file__).resolve().parents[1]


def test_load_verified_sony_profile():
  path = ROOT / "profiles/sony/bravia-vh2-pa.yaml"
  prof = load_profile(path)
  assert prof.status == "verified"
  assert prof.id == "sony-bravia-vh2-pa"
  assert "com.sony.dtv.tvx" in prof.protected
  assert "com.google.android.apps.tv.launcherx" in prof.disable_extreme
  assert prof.disable_safe
  assert "com.google.android.apps.tv.launcherx" not in prof.disable_safe


def test_overlap_raises(tmp_path: Path):
  bad = tmp_path / "bad.yaml"
  bad.write_text(
    """
id: bad
status: experimental
protected_packages: []
disable_candidates:
  safe: [com.example.a]
  extreme: [com.example.a]
""",
    encoding="utf-8",
  )
  with pytest.raises(ProfileError):
    load_profile(bad)


def test_protected_in_disable_list_raises(tmp_path: Path):
  bad = tmp_path / "bad2.yaml"
  bad.write_text(
    """
id: bad2
status: planned
protected_packages: [com.example.a]
disable_candidates:
  safe: [com.example.a]
  extreme: []
""",
    encoding="utf-8",
  )
  with pytest.raises(ProfileError):
    load_profile(bad)