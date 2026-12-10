# Contributing to Coral Ledger

Help players find their next useful action. Keep changes focused, explain the player-facing benefit, and include evidence for new game requirements.

## Development

Start with [AGENTS.md](AGENTS.md) for architecture, save-handling rules and the build pipeline. Python’s standard library is sufficient for the updater and demo.

```sh
python3 scripts/build_demo.py
xdg-open demo-output/index.html
```

The demo is fictional and safe to share. For changes that read saves or alter the update pipeline, run `python3 test_update.py --save /path/to/your/save.sav`. That integration test creates temporary copies and verifies that the source save remains unchanged. It requires a supported save and is not a save-free test suite.

Generated pages belong in the output directory, not in a source commit. Add new runtime dependencies to the appropriate lists in `update.py` so builds and change detection include them.

## Quest and reference corrections

Provide a source URL, the relevant game version if known, and the exact requirement or trigger that changed. Mark uncertain internal quest mappings explicitly. Update cached data and provenance together. The normal updater must never need web access.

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
