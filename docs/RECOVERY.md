# Recovery

Pure TV changes are designed to be **reversible**.

## Snapshots

Every `apply --yes --snapshot PATH` run writes JSON containing:

- `packages_disabled` — packages the engine disabled during that session
- `enabled_before` / `disabled_before` — inventory at apply time
- `profile_id`, `mode`, `serial`, timestamp

Store snapshots outside git (`.gitignore` covers `backups/`).

## Re-enable packages

```bash
python3 recovery/restore_snapshot.py HOST:5555 backups/snapshot.json
```

Dry-run preview:

```bash
python3 recovery/restore_snapshot.py HOST:5555 backups/snapshot.json --dry-run
```

## Rollback scripts

| Script | Action |
|--------|--------|
| `recovery/rollback_stages.sh` | Calls `restore_snapshot.py` |
| `recovery/full_restore.sh` | Snapshot restore + optional HOME reset |
| `recovery/restore_home.sh` | Inspect or set HOME activity |

Example full rollback:

```bash
./recovery/full_restore.sh HOST:5555 backups/snapshot.json \
  com.google.android.apps.tv.launcherx/.home.HomeActivity
```

## Health check after rollback

```bash
python3 -m puretv.cli HOST:5555 health --profile profiles/sony/bravia-vh2-pa.yaml
```

Reboot the TV if the HOME stack behaves inconsistently.