# Sony BRAVIA — Regression Report 15

**Device:** KD-75X86J · BRAVIA_VH2_PA · MT5895 · Android 12 · `192.168.29.137:5555`  
**Date:** 2026-12-04  
**Prior acceptance:** revoked → revalidated after recovery  

---

## Defects reported

1. Third-party app settings appeared reset.  
2. Third-party apps missing from HOME.

---

## Root causes (evidence-based)

### A. Apps missing from HOME — **Pure TV package visibility (confirmed)**

| Evidence | Detail |
|----------|--------|
| Installed launcher | `io.github.gorg666.puretv` **v0.1.0** (pre-hotfix) |
| UI dump before fix | Only brand/inputs; **no app tiles** |
| Same class of bug as DEXP | Missing `<queries>` / visibility on API 30+ launchers |
| After `install -r` **v0.3.1/0.3.2** | `PureTV-Apps: discover leanback=26 … unique=25` |
| UI after fix | ACBridge, HDrezka, MSX, Netflix, Nova, NUM, YouTube, Twitch, Кинопоиск, VLC, … |

**Not caused by uninstall of user apps.** Third-party package list matches pre-optimization baseline (+ Pure TV / BRAVIA Pure).

### B. “Settings reset” — **not a mass wipe of user streaming apps**

Audit of `logs/operations.log` + storage cleanup session `20261203-135227`:

| Operation | Packages | Effect on user streaming apps |
|-----------|----------|--------------------------------|
| `pm clear --cache-only` | Kinopoisk, NUM, VK, MSX, Twitch, HDrezka, RuStore, Play, IME | Cache only — **settings/auth data dirs not cleared by this command** |
| `pm clear --user 0` | Level‑1 **disabled** ad/telemetry only (Samba, seeds.iot, demos, promos, feedback, …) | **Does not include** Kinopoisk/NUM/VK/Twitch/VLC/etc. |
| `uninstall-system-updates` | Inventoried, **explicitly NOT done** on Sony | — |
| `pm uninstall` of user apps | **Not found** in Sony ops log | — |

Package metadata after recovery:

- User apps retain **original `firstInstallTime`** (e.g. Kinopoisk 2026-04-15, Twitch 2026-08-02).  
- Google account `gosha2012ko@gmail.com` and Yandex Passport still present in `dumpsys account`.  
- No evidence of `pm clear` on user media apps.

**Possible soft impact (not full data wipe):** cache-only clears can drop *cache-stored* session artifacts if an app mis-stores them under `cacheDir`. That is not recoverable from ADB backups (no `/data/data` dumps were taken).  

**Backups available:** package/enablement snapshots + settings dumps — **not** per-app SharedPreferences/databases. Physical restore of wiped app private data is **impossible** from existing backups if any such wipe had occurred. For streaming apps, wipe is **not evidenced**.

---

## Recovery actions taken

1. **No full optimization rollback** (not required).  
2. Installed Pure TV **v0.3.1** then **v0.3.2** with `adb install -r` (same applicationId/signature; favorites retained).  
3. Reasserted HOME → Pure TV.  
4. Did **not** re-enable Level‑1 ad packages (not needed for user apps).  
5. Did **not** clear any further data.

---

## Functional acceptance (post-fix)

| Check | Result |
|-------|--------|
| Third-party packages present | Yes (matches baseline set) |
| HOME catalog | Yes — leanback discover ~25 apps; UI shows media apps |
| YouTube launch | OK (`MainActivity`) |
| Twitch launch | OK |
| Кинопоиск launch | OK via leanback SplashActivity (`monkey`/component) |
| GMS / Play / WebView enabled | Yes |
| Wi‑Fi | Connected; `cname=android.uid.system` |
| Accounts | Google + Yandex present |
| HDMI inputs listed on HOME | Yes |
| Launcher PSS | ~35–43 MB (acceptable; not optimized further) |
| MemAvailable | ~964 MB |

VPN (`com.v2raytun.android`): **not installed** on this Sony (absent before/after — not a regression from clear).

---

## Pure TV engine changes (v0.3.2)

- `puretv.safety`: blocks `pm clear` (data), uninstall, uninstall-system-updates, account cmds, `/data` wipes via `AdbClient.shell`.  
- Cache clear only via `clear_cache_only(..., i_understand_this_only_clears_cache=True)`; GMS/Play refused.  
- Automated tests: `tests/test_safety.py`.

---

## What cannot be restored from backups

- Per-app private files if they had been deleted (no data-level backup).  
- For user streaming apps: **no proven deletion** — re-login only if an app still prompts after cache-only side effects.

---

## Policy going forward

Priority is application functionality over RAM savings. Engine apply remains **disable-user only**. Any data-destructive op requires separate explicit consent and is blocked by default.
