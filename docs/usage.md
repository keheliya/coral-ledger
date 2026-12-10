[← Back to Coral Ledger](../README.md)

# Coral Ledger · Advanced usage

An offline Coral Island progress tracker that turns your saves into a dense collection dashboard, day planner, and quest guide.

Requires Python 3.10+ on Linux (including Steam Deck). Clone the project and run it after saving:

```sh
git clone git@github.com:keheliya/coral-ledger.git ~/coral-ledger
cd ~/coral-ledger
```

Run this command after saving, or from a scheduler:

```sh
python3 update.py
```

It runs entirely offline using Python's standard library. It reads the newest `ManualSave*.sav`, `MidDayAutoSave.sav`, or `EndOfDayAutoSave.sav` in the installed game's `World_0` directory. It ignores `Singleplayer.sav` and other metadata files. The newest file is chosen by modification time. The game save is never modified.

Open `index.html`, `planner.html`, `story.html`, or `reference.html`. Refresh an already-open browser tab after an update. Changes in unsaved gameplay cannot be detected.

## Change detection and publication

- `UNCHANGED` means the save SHA-256 and all code/reference inputs match the last successful update and the output hashes still match. Page timestamps are left alone.
- `UPDATED` means a new complete generation was built and published. A code or reference-data change also triggers a rebuild even if the save is unchanged.
- `SKIP` means another updater holds the lock. Concurrent runs do not publish competing generations.
- `ERROR` exits with status 1. A save that is truncated, changes during analysis, or uses an unsupported format is rejected before publication. Previous pages stay available. The next scheduled run retries.

The updater builds in an isolated temporary directory, checks the save again, then switches `.current` atomically. The public HTML/JSON files are symlinks through that pointer. `.generations` retains the current and previous successful generations. Keep these hidden directories when copying the dashboard folder. Individual HTML files are self-contained, but links between tabs require the other HTML files alongside them.

`update-state.json` records the successfully analyzed save path/hash, build-input hashes, output hashes and update time. `guide-coverage.json` identifies cached walkthroughs, mail references, heart-event references and unmapped active records. Do not manually edit generated files. Update the reference JSON or builder scripts instead.

## Options

```sh
# Force regeneration, for example after troubleshooting.
python3 update.py --force

# Follow a different world directory.
python3 update.py --save-dir /path/to/World_1

# Follow only a particular save, even when an autosave is newer.
python3 update.py --save /path/to/ManualSave0.sav

# Generate an independent preview without replacing the main pages.
python3 update.py --output /tmp/coral-ledger-preview --verbose
```

The default path is constructed from the current user's home directory. Run as the user who owns your game saves. `--save-dir` and `--save` are mutually exclusive. The command works from any working directory and requires no virtual environment, browser or web access.

## Cron

If cron is installed and running, add this with `crontab -e` to check every five minutes:

```cron
*/5 * * * * /usr/bin/python3 "$HOME/coral-ledger/update.py" >> "$HOME/coral-ledger/update.log" 2>&1
```

Install and enable cron separately if your system does not provide it. Sample user-systemd units are provided in [`scheduling/`](../scheduling/) as an alternative. To install and enable those units:

```sh
mkdir -p ~/.config/systemd/user
cp ~/coral-ledger/scheduling/coral-ledger.service ~/.config/systemd/user/
cp ~/coral-ledger/scheduling/coral-ledger.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now coral-ledger.timer
```

The timer runs while your user systemd session is active, with an initial check after one minute and another five minutes after each run. It does not wake a suspended Deck. View logs with `journalctl --user -u coral-ledger.service`; stop it with `systemctl --user disable --now coral-ledger.timer`. Use either cron or the timer. Scheduling is opt-in. Adjust paths in the examples if you cloned elsewhere.

## Offline reference coverage

The folder includes the item and donation registries, fish routes and date windows, land crops and shop stock, achievement definitions and English text, quest walkthroughs, mail records and heart-event triggers. It also includes all 32 cached offering bundles, town attraction materials, and underwater seed recipes, rendered in `reference.html`.

Later guardian, museum, ocean, town-development and expedition guides are cached now. Newly active mail quests and supported heart-event helpers get instructions derived from their cached records. A previously unseen or ambiguous internal quest ID remains visible with an explicit “unmapped” notice rather than fabricated steps or a failed update. [`reference-sources.json`](../data/reference/reference-sources.json) lists provenance and cache checksums. External source links need internet only if you choose to open them; the scheduled script never follows them.

This is a frozen reference catalog, not a live wiki mirror. A game update introducing new items, requirements or save serialization needs a deliberate cache/parser update. The parser currently validates save format **252**. Unknown formats fail safely. Some internal quest-to-guide mappings remain provisional and are labeled. Saved completion flags and historical counts are used; current inventory and Steam account achievement unlocks are not inferred.

## Verification

```sh
python3 tests/test_update.py
```

Tests build temporary snapshots with network sockets disabled, verify unchanged-save skipping, newer autosave selection, changed date/weather/rank/catches/shipping, failed-save preservation, locking, output repair, force rebuild, generation retention, future quest transitions, donation/achievement totals and HTML escaping. The source save's hash is checked before and after.

Use `update.py` as the entry point; the remaining builders operate on prepared data in a staging directory.
