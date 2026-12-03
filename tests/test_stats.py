import pytest
from stats import median, p95, percentile


def test_median_odd():
  assert median([3, 1, 2]) == 2


def test_median_even():
  assert median([4, 1, 3, 2]) == 2.5


def test_p95_basic():
  values = list(range(1, 21))
  assert p95(values) == pytest.approx(19.05, rel=0, abs=0.02)


def test_empty_raises():
  with pytest.raises(ValueError):
    median([])
  with pytest.raises(ValueError):
    percentile([], 50)