# Repository architecture

Coral Ledger is a checkout-based, standard-library Python application. Users do
not need to install a package or build frontend assets to generate their pages.

```text
update.py                  Stable command-line entry point
src/coral_ledger/           Save parser, updater, and build manifest
  builders/                Collection, planner, story, and reference generators
assets/                    Browser JavaScript and CSS embedded into generated HTML
data/reference/            Offline game catalogs, guides, and source provenance
tests/                     Save integration tests and demo/browser-logic checks
scripts/                   Demo, screenshots, and maintainer utilities
docs/                      Usage, architecture, and screenshot documentation
scheduling/                Optional cron/systemd integration examples
.github/                   CI workflows and issue templates
```

## Build contract

`update.py` loads the `coral_ledger` package from `src/` and delegates to
`updater.main()`. Paths are resolved relative to the checkout, not the caller's
working directory. `pipeline.py` owns the runtime input manifest and build order.

1. The updater locks the destination and takes a stable read of the chosen save.
2. `read_inputs()` snapshots source code, browser assets, and reference data.
   Hashes of these bytes participate in change detection.
3. `stage_inputs()` copies builders, their helpers, assets, and catalogs into an
   isolated flat workspace. Basename collisions are rejected. The parser writes
   save-derived JSON there; builders run in the documented order.
4. Outputs are validated, then the save and source inputs are checked again.
5. A complete generation is published through an atomic `.current` symlink swap.
   The current and previous successful generations are retained.

Builders deliberately operate on files beside their staged script. They are
script entry points, not importable application services. Never run a builder
directly from `src/`; use the updater or demo script. This preserves the existing
build isolation while keeping the source tree organized.

The demo uses the same manifest and staging function, substituting fictional
progress for the save parser. Runtime dependencies remain standard-library only.
Node.js and Playwright are optional development tools.

## Where changes belong

- Save decoding and Unreal property handling: `src/coral_ledger/save_reader.py`
  and `read_properties.py`.
- Build orchestration, locks, and publication: `src/coral_ledger/updater.py`.
- Input declarations and execution order: `src/coral_ledger/pipeline.py`.
- Page generation and guide mapping: `src/coral_ledger/builders/`.
- Client-side planner logic and shared styling: `assets/`.
- Cached game requirements and provenance: `data/reference/`.

Add runtime inputs to the manifest when introducing dependencies. Update cached
reference files and their provenance together. Do not make scheduled builds
fetch data. The provenance manifest's `file` values are relative to its directory.
`DT_Fish.json` and `journal-crops.json` are supplemental cached source material;
they are retained but are not currently runtime inputs.

## Output compatibility

The default output stays in the checkout root to preserve existing bookmarks and
scheduler configurations. Generated pages, JSON, locks, and generations remain
ignored by Git. For a physically separate output directory, use:

```sh
python3 update.py --output /path/to/coral-dashboard
```

Do not move `.current` or individual generation directories manually. Existing
published pages remain available during a source upgrade; the next updater run
rebuilds because the input fingerprint changes.

See [CONTRIBUTING.md](../CONTRIBUTING.md) for validation commands. Save integration
tests run locally with temporary copies; public CI uses fictional progress only.
