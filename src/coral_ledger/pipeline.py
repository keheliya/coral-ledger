"""Source manifest and the isolated workspace contract shared by builds and demos.

Builders run as scripts inside a disposable flat workspace. Source paths remain
explicit so fingerprints include application code, assets, and reference inputs.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REFERENCE_DIR = ROOT / "data" / "reference"
BUILDERS = (
    "enrich.py", "build_detailed.py", "make_dense.py", "prepare_planner.py",
    "build_planner.py", "build_story.py", "build_reference.py",
)
_HELPERS = ("render_meta.py", "quest_guides.py", "offline_guides.py")
_REFERENCES = (
    "DT_InventoryItems.json", "DA_InventoryItemsEngineData.json",
    "DT_TagBasedItemGeneric.json", "DT_ItemTag.json", "DT_ArtifactDonationList.json",
    "DT_BugsDonationList.json", "DT_FishDonationList.json", "DT_FossilDonationList.json",
    "DT_GemsDonationList.json", "DT_OceanCritterDonationList.json", "fish.json",
    "crops.json", "general-store-shop-items.json", "game-en.json", "achievements.json",
    "quest-walkthroughs.json", "mail-data.json", "heart-events.json", "offerings.json",
    "attractions.json", "underwater-seeds-item-mixing-data.json",
)
REFERENCES = tuple("data/reference/" + name for name in _REFERENCES)
STAGED_CODE = (
    *("src/coral_ledger/builders/" + name for name in (*BUILDERS, *_HELPERS)),
    "src/coral_ledger/read_properties.py",
    "assets/planner-core.js", "assets/dashboard-base.css",
)
CODE = (
    "update.py", "src/coral_ledger/__init__.py", "src/coral_ledger/updater.py",
    "src/coral_ledger/pipeline.py", "src/coral_ledger/save_reader.py", *STAGED_CODE,
)
OUTPUTS = [
    "data.json", "shipping-save.json", "offerings-save.json", "story-save.json",
    "unlocks-save.json", "detailed-data.json", "extra-progress.json", "planner-data.json",
    "story-progress.json", "guide-coverage.json", "index.html", "planner.html",
    "story.html", "reference.html",
]


def read_inputs():
    """Snapshot all runtime dependencies once for hashing and staging."""
    return {name: (ROOT / name).read_bytes() for name in REFERENCES + CODE}


def stage_inputs(destination, inputs):
    """Materialize the builders' flat workspace from an input snapshot."""
    destination.mkdir(parents=True, exist_ok=True)
    names = [Path(name).name for name in REFERENCES + STAGED_CODE]
    if len(names) != len(set(names)):
        raise ValueError("Build inputs have conflicting workspace filenames")
    for name in REFERENCES + STAGED_CODE:
        (destination / Path(name).name).write_bytes(inputs[name])
