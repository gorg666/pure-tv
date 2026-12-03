# Roadmap

## v0.1.x (current)

- [x] Engine CLI with discover / inventory / dry-run / apply / health
- [x] Verified Sony BRAVIA VH2 PA profile
- [x] Snapshot rollback and short benchmarks
- [ ] Native launcher APK (maintained outside `engine/` tree)

## v0.2

- [ ] Profile validator with on-device diff reports
- [ ] Yandex YAOS and Xiaomi candidate lists from community hardware
- [ ] Benchmark HTML dashboard templates

## v0.3

- [ ] Optional GUI installer
- [ ] Profile signing / checksum manifest
- [ ] Longer soak test harness (distinct from v0.1 short benches)

## Non-goals

- Tweaking `background_process_limit` or claiming freezer state from null settings alone
- Irreversible system partition edits