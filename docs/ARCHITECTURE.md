# Architecture

Pure TV is a small toolkit made of four cooperating layers:

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│  installer  │────▶│ engine/puretv │────▶│  profiles/*.yaml │
└─────────────┘     └──────┬───────┘     └─────────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
          benchmarks    recovery    launcher APK*
```

\* The lightweight launcher application is built from separate Android sources (not included in the initial engine-only checkout).

## Engine (`engine/puretv`)

| Module | Responsibility |
|--------|----------------|
| `adb.py` | Subprocess wrapper targeting TCP `host:port` serials |
| `discover.py` | `getprop` harvest and platform heuristics |
| `inventory.py` | Enabled/disabled package sets via `pm list` |
| `profile_loader.py` | YAML profile parsing and validation |
| `optimize.py` | Dry-run plans, dependency skips, `pm disable-user`, snapshots |
| `health.py` | Boot, HOME resolver, memory, protected package checks |
| `cli.py` | argparse subcommands |

### Guardrails

- All disables use `pm disable-user --user 0` (reversible with `pm enable`).
- The engine **does not** modify `background_process_limit`.
- The engine **does not** treat null settings keys as proof of freezer state.

## Profiles

Device-specific package candidates with `safe` and `extreme` tiers plus `protected_packages`. Status must be `verified`, `experimental`, or `planned`.

## Recovery

JSON snapshots written at apply time list `packages_disabled`. Shell helpers re-enable packages and optionally reset HOME.

## Benchmarks

Short, scripted measurements (`bench_home.py`, `bench_mem.py`) feed `report_export.py`, which computes **median** and **p95** from real samples only.

## Data flow (apply)

1. `discover` chooses profile hints.
2. `dry-run` builds a CSV plan (skip missing/protected/dependency).
3. `apply --yes --snapshot` disables packages and writes snapshot JSON.
4. `health` verifies boot, HOME, memory, and protected packages.