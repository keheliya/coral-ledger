# Contributing to Coral Ledger

Help players find their next useful action. Keep changes focused, explain the player-facing benefit, and include evidence for new game requirements.

## Development

Start with [the architecture guide](docs/architecture.md) for the repository layout and build contract, and [AGENTS.md](AGENTS.md) for save-handling rules. Python’s standard library is sufficient for the updater and demo.

```sh
python3 scripts/build_demo.py
xdg-open demo-output/index.html
```

The demo is fictional and safe to share. For changes that read saves or alter the update pipeline, run `python3 tests/test_update.py --save /path/to/your/save.sav`. That integration test creates temporary copies and verifies that the source save remains unchanged. It requires a supported save and is not a save-free test suite.

Generated pages belong in the output directory, not in a source commit. Add new runtime dependencies to the appropriate lists in `src/coral_ledger/pipeline.py` so builds and change detection include them.

## Checks

Run the public checks without a game installation or private save:

```sh
python3 -m unittest discover -s tests -p test_demo.py -v
python3 scripts/build_demo.py
node tests/check_planner.js
python3 tests/check_quest_guides.py
```

The last two checks require Node.js. For a custom demo directory, pass its path as the planner test's first argument and as `--pages` to the quest test. The quest test also accepts `--node /path/to/node`. CI runs these checks on Python 3.10 and 3.14.

The save integration suite is separate because it requires a real supported save. It covers locking, unchanged skips, input invalidation, atomic publication, and failure recovery using temporary copies. Never commit those saves or publish their outputs.

## Quest and reference corrections

Provide a source URL, the relevant game version if known, and the exact requirement or trigger that changed. Mark uncertain internal quest mappings explicitly. Update cached data and provenance together in `data/reference/`. The normal updater must never need web access.

## Reproduce the README screenshots

Screenshot tooling is optional development tooling, separate from the dependency-free updater:

```sh
python3 -m venv .venv-screenshots
. .venv-screenshots/bin/activate
pip install playwright==1.58.0
python -m playwright install chromium
python scripts/build_demo.py
python scripts/capture_screenshots.py
```

On a Linux machine missing browser libraries, use Playwright’s documented `install --with-deps chromium` setup. Screenshots are real browser captures of the fictional demo, stored in `docs/screenshots/`. Do not use a private save to regenerate public screenshots.

The **Refresh demo screenshots** GitHub Actions workflow performs the same capture and checks for browser JavaScript errors. It can also be run manually from the Actions tab.

## Submit a change

1. Describe the problem and the resulting behavior.
2. Run checks appropriate to the change, and say what you verified.
3. Check that your diff contains no source saves, local snapshots, credentials or personal paths.
4. Open a pull request. Use fictional examples for screenshots and reproductions.

Please keep source attributions. Third-party game assets and extracted data do not become your own work merely because they are included here.

## Repository discoverability (maintainers)

To apply the project description and GitHub topics with an authenticated GitHub CLI:

```sh
sh scripts/configure_github.sh
```

This sets relevant topics such as `coral-island`, `steam-deck`, `game-companion`, `progress-tracker`, and `offline`. It requires repository administration access. It does not publish announcements or contact other users.
