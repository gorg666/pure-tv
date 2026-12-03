#!/usr/bin/env python3
"""Merge benchmark JSON files into HTML + JSON summary (median / p95)."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any

from stats import median, p95


def load_runs(paths: list[Path]) -> list[dict[str, Any]]:
  runs: list[dict[str, Any]] = []
  for path in paths:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
      runs.append(data)
  return runs


def summarize_run(run: dict[str, Any]) -> dict[str, Any]:
  name = str(run.get("benchmark", "unknown"))
  summary: dict[str, Any] = {"benchmark": name}
  if "samples" in run:
    vals = [float(x) for x in run["samples"]]
    summary.update(
      {
        "median": median(vals),
        "p95": p95(vals),
        "unit": "ms",
        "count": len(vals),
      }
    )
  elif "samples_kb" in run:
    vals = [float(x) for x in run["samples_kb"]]
    summary.update(
      {
        "median": median(vals),
        "p95": p95(vals),
        "unit": "kb",
        "count": len(vals),
      }
    )
  else:
    summary["note"] = "no samples in input"
  return summary


def render_html(summaries: list[dict[str, Any]]) -> str:
  rows = []
  for item in summaries:
    rows.append(
      "<tr>"
      f"<td>{html.escape(item['benchmark'])}</td>"
      f"<td>{html.escape(str(item.get('count', '-')))}</td>"
      f"<td>{item.get('median', '-')}</td>"
      f"<td>{item.get('p95', '-')}</td>"
      f"<td>{html.escape(str(item.get('unit', '')))}</td>"
      "</tr>"
    )
  body_rows = "\n".join(rows)
  return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Pure TV benchmark report</title>
  <style>
    body {{ font-family: system-ui, sans-serif; background: #1a1d21; color: #fff; padding: 2rem; }}
    table {{ border-collapse: collapse; width: 100%; max-width: 720px; }}
    th, td {{ border: 1px solid #3EE0B0; padding: 0.5rem 0.75rem; text-align: left; }}
    th {{ color: #3EE0B0; }}
  </style>
</head>
<body>
  <h1>Pure TV benchmarks</h1>
  <p>Aggregated from on-device runs (no fabricated samples).</p>
  <table>
    <thead>
      <tr><th>Benchmark</th><th>N</th><th>Median</th><th>p95</th><th>Unit</th></tr>
    </thead>
    <tbody>
{body_rows}
    </tbody>
  </table>
</body>
</html>
"""


def main() -> int:
  parser = argparse.ArgumentParser(description="Export benchmark report")
  parser.add_argument("inputs", nargs="+", type=Path, help="JSON result files")
  parser.add_argument("--out-json", type=Path, required=True)
  parser.add_argument("--out-html", type=Path, required=True)
  args = parser.parse_args()

  runs = load_runs(args.inputs)
  summaries = [summarize_run(r) for r in runs]
  payload = {"runs": runs, "summaries": summaries}

  args.out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
  args.out_html.write_text(render_html(summaries), encoding="utf-8")
  print(f"wrote {args.out_json} and {args.out_html}")
  return 0


if __name__ == "__main__":
  raise SystemExit(main())