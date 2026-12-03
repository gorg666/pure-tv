"""Small statistics helpers for benchmark export."""

from __future__ import annotations

import math
from collections.abc import Sequence


def median(values: Sequence[float]) -> float:
  if not values:
    raise ValueError("median requires at least one sample")
  ordered = sorted(float(v) for v in values)
  n = len(ordered)
  mid = n // 2
  if n % 2:
    return ordered[mid]
  return (ordered[mid - 1] + ordered[mid]) / 2.0


def percentile(values: Sequence[float], p: float) -> float:
  if not values:
    raise ValueError("percentile requires at least one sample")
  if p < 0 or p > 100:
    raise ValueError("percentile p must be between 0 and 100")
  ordered = sorted(float(v) for v in values)
  if len(ordered) == 1:
    return ordered[0]
  rank = (p / 100.0) * (len(ordered) - 1)
  lo = math.floor(rank)
  hi = math.ceil(rank)
  if lo == hi:
    return ordered[lo]
  weight = rank - lo
  return ordered[lo] * (1 - weight) + ordered[hi] * weight


def p95(values: Sequence[float]) -> float:
  return percentile(values, 95.0)