# Coral Ledger

Coral Ledger is an offline Coral Island save analyzer and static dashboard. Use **Coral Ledger** as the product name in page titles, headings, documentation and scheduler descriptions. Keep actual player/farm names and upstream game/source names intact.

## Workflow

- Use `python3 update.py` as the supported entry point. It works from any working directory and needs only the Python standard library.
- For previews, run `python3 update.py --output /tmp/coral-ledger-preview`. Use `--save` for a specific fixture or `--save-dir` for another world.
- Edit builders and reference inputs, then regenerate. Do not edit generated HTML or JSON directly: public outputs are symlinks through `.current` into `.generations`.
- `src/coral_ledger/pipeline.py` defines `CODE`, `REFERENCES`, `BUILDERS` and `OUTPUTS`. Update these lists when introducing a build dependency, builder or generated artifact so fingerprinting and staged builds remain complete.
- Keep the updater offline. Cache new reference data during development, record its provenance in `data/reference/reference-sources.json`, and link sources in the rendered guides. Scheduled runs must never fetch wiki pages or call web APIs.

## Architecture

Read [docs/architecture.md](docs/architecture.md) for the source/staging contract. Application code lives in `src/coral_ledger/`, page scripts in its `builders/` directory, browser code in `assets/`, and cached catalogs in `data/reference/`. Builders run only inside an isolated workspace; do not import or execute them from the source directory. The root `update.py` is a thin compatibility entry point.

- `save_reader.py` decodes compressed GVAS frames and extracts progress. `read_properties.py` reads Unreal tagged properties. The supported save format is currently 252.
- `enrich.py` combines extracted collections, shipping and offerings with the cached catalogs.
- `build_detailed.py` and `make_dense.py` generate the collection dashboard.
- `prepare_planner.py`, `planner-core.js` and `build_planner.py` generate the day planner.
- `build_story.py`, `offline_guides.py` and `quest_guides.py` generate achievement tables and active-quest dialogs.
- `build_reference.py` generates the offline offering, attraction and ocean-seed reference page.

## Save handling and data integrity

- Never modify a real game save. Tests and experiments must use temporary copies or synthetic data.
- Preserve stable-read checks, the exclusive updater lock, input/output fingerprints, staging validation and atomic publication through `.current`.
- An unchanged save with unchanged inputs and intact outputs must leave the published files untouched. Corrupt or unsupported saves must fail before publication and preserve the previous generation.
- Use save-derived dates, names, weather, ranks, counts and completion states. Do not hard-code a particular player's snapshot into templates or guides.
- Keep saved flags separate from independently observed progress. Do not infer current inventory, area access, or Steam unlocks from historical counters.
- Label uncertain guide mappings and missing reference data explicitly. New or unmapped quest IDs must remain visible without inventing requirements or preventing the entire dashboard from rebuilding.
- Escape save/reference strings for HTML and embedded JavaScript. Player names must never become executable markup.

## UI

Keep the information-heavy layout: compact padding, readable tables, useful counts and short explanations. Maintain responsive scrolling, keyboard-accessible controls, modal labels and source links. Pages should work from local files without remote fonts, scripts or services.

## Validation

- For parser, updater, pipeline or progress-rendering changes, run `python3 tests/test_update.py`. This uses temporary outputs, disables network sockets, and checks the real source save is unchanged.
- Run `python3 -m unittest discover -s tests -p test_demo.py -v` for save-free offline and provenance checks.
- Build the fictional demo with `python3 scripts/build_demo.py`, then run `node tests/check_planner.js` and `python3 tests/check_quest_guides.py`. These browser-logic checks require Node.js and accept a custom demo output path. Public CI must use fictional data only.
- For a naming or documentation change, rebuild and inspect the affected output. Do not add implementation-mirroring tests for trivial edits.
- Use Playwright for visual checks when Chromium can launch. This agent environment has previously blocked browser launch; report that limitation rather than claiming a visual pass.
- After regeneration, run the updater once more and confirm `UNCHANGED` when no further inputs changed.

## Repository and scheduling

Keep gameplay snapshots, source saves, local paths/player data, virtual environments, logs, caches and generated generations out of a public release unless deliberately sanitized and intended as fixtures. Preserve attribution for cached third-party game data; do not invent a license for it.

Scheduler examples live in `scheduling/coral-ledger.service` and `scheduling/coral-ledger.timer`. Local paths in these examples must match the installation. Do not enable scheduling or publish to GitHub merely as part of editing docs or rebuilding pages.
