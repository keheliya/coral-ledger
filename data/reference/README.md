# Offline reference data

This directory contains cached game catalogs and quest instructions. Normal
updates read these files locally and never fetch data from the internet.

[`reference-sources.json`](reference-sources.json) records source URLs, cache dates,
and SHA-256 checksums. Its filenames are relative to this directory. Preserve
attribution and update checksums when deliberately refreshing a catalog.

Runtime inputs are explicitly listed in
[`pipeline.py`](../../src/coral_ledger/pipeline.py). `DT_Fish.json` and
`journal-crops.json` are supplemental source material retained for future work.
Do not put save-derived data, personal snapshots, or generated HTML here.
