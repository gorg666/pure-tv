# Pure TV

**Less bloat. More speed.**  
**Меньше мусора. Больше скорости.**

Независимый лёгкий набор для оптимизации Smart TV: собственный нативный лаунчер, профили debloat под устройства, измеримый прирост производительности и обратимые изменения системы.

## Возможности

- **Лаунчер** (`io.github.gorg666.puretv`) — HOME для Android TV, пульт, избранное, перестановка, HDMI, системные ярлыки, EN/RU, кэш иконок на диске, без постоянной отрисовки в простое, без рекламы и аналитики
- **Engine** — обнаружение по ADB, инвентаризация, dry-run / apply, healthcheck
- **Recovery** — снимки конфигурации и откат
- **Профили** — проверен Sony BRAVIA VH2; остальные OEM — planned/experimental
- **Benchmark** — RAM/PSS, HOME, cold/warm, median/p95, JSON/HTML

## Быстрый старт

1. Включите ADB/сетевую отладку на ТВ.
2. Установите APK из [Releases](https://github.com/gorg666/pure-tv/releases).
3. Назначьте Pure TV домашним приложением.
4. При необходимости запустите engine с профилем (сначала dry-run).

```bash
python3 -m pip install -e "./engine[dev]"
export PURETV_TARGET="TV_IP:5555"
python3 -m puretv.cli "$PURETV_TARGET" discover
python3 -m puretv.cli "$PURETV_TARGET" dry-run --profile profiles/sony/bravia-vh2-pa.yaml
./installer/puretv-install.sh
```

Скрипт для Windows помечен как **непроверенный**.

## Устройства

| Устройство | Статус |
|------------|--------|
| Sony KD-75X86J · BRAVIA_VH2_PA · MT5895 · Android 12 | **Проверено** |
| DEXP / HKC lakeside · m7332 · HKC_4K_GTV_PA · Android 11 | **Проверено (удалённо)** |
| Другие Sony BRAVIA | Experimental |
| Другие DEXP (несовпадающий fingerprint) | Сначала inventory — не применять автоматически |
| Yandex, Xiaomi, TCL, Hisense, Philips | Planned |
| Generic Android TV / Google TV | Planned |

## Результаты измерений

Ориентиры экспериментальной конфигурации на KD-75X86J: HOME ~210→58 ms, PSS лаунчера ~107→28 MB, MemAvailable ~758→~1300 MB, свободное место ~5.7→~33%, 0 кадров за 15 с в простое.

Приёмка **Pure TV v0.2.0** (DEXP lakeside, удалённо): HOME warm median ~116 ms (после YouTube ~84.5 ms), cold ~486 ms, PSS ~37 MB, MemAvailable ~680–900 MB, `/data` ~24% свободно. Профиль: `profiles/dexp/hkc-lakeside-m7332.yaml` — только при совпадении props/fingerprint. Подробности: `benchmarks/results/acceptance-0.2.0-dexp-lakeside.json`.

Приёмка **Pure TV v0.1.0** (Sony VH2, короткий бенч): HOME warm median/p95 **86.5/88 ms**, cold ~628 ms, PSS ~31 MB, MemAvailable ~1.35 GB, idle frames **0**, YouTube cold/warm ~541/~338 ms. Подробности: `benchmarks/results/acceptance-0.1.0.json`.

Многочасовой endurance был **прерван досрочно** и **не** заявляется как пройденный 6-часовой тест.

## Документация

- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/RECOVERY.md](docs/RECOVERY.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## Ограничения

- Профили Sony VH2 и DEXP lakeside проверены отдельно; не смешивать списки пакетов между OEM.
- Debloat может отключить OEM-функции — всегда dry-run и снимок для recovery.
- Root и кастомные прошивки не требуются и не поддерживаются.

## Лицензия

MIT © 2026 gorg666 — [LICENSE](LICENSE).
