<div align="center">

# Coral Ledger

**Know what’s left. Plan what’s next.**

A save-powered companion for [**Coral Island**](https://store.steampowered.com/app/1158160/Coral_Island/): collection progress, daily planning, and quest instructions in one local dashboard.

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#quick-start)
[![Linux & Steam Deck](https://img.shields.io/badge/Linux_%26_Steam_Deck-supported-173b45)](#compatibility)
[![Offline](https://img.shields.io/badge/works-offline-237b68)](#what-you-can-do)
[![Read-only saves](https://img.shields.io/badge/saves-read_only-237b68)](#does-it-change-my-save)
[![GitHub stars](https://img.shields.io/github/stars/keheliya/coral-ledger?style=flat&color=edbf73)](https://github.com/keheliya/coral-ledger/stargazers)

[Quick start](#quick-start) · [Try the demo](#try-it-without-a-save) · [Screenshots](#see-it-in-action) · [Report a problem](https://github.com/keheliya/coral-ledger/issues/new/choose) · [Coral Island on Steam](https://store.steampowered.com/app/1158160/Coral_Island/)

</div>

![Coral Ledger collection dashboard showing caught, donated, offered and shipped progress, with compact item tables](docs/screenshots/dashboard.png)

*Actual generated pages, shown with fictional demo progress. Screenshots contain no player save data.*

Caught it. Donated it. But did you ship it?

Coral Ledger reads your saved progress and puts those answers side by side. Find the fish you still need, compare crops for the days left in the season, and open instructions for an active quest—without maintaining another checklist by hand.

## What you can do

| Your next question | Coral Ledger’s answer |
| --- | --- |
| **What’s missing from my collection?** | Caught, donated, offered and shipped history across fish, insects, ocean critters, artifacts, fossils and gems. |
| **What should I fish for today?** | Routes filtered by season, date, weather and time, ranked by unfinished collection goals. |
| **What can I still grow this season?** | Crop comparisons using growth time, regrowth, seed costs, town-rank stock and remaining harvests. |
| **How do I finish this quest?** | Buttons beside active records open cached steps, materials, locations and source links. Uncertain mappings are labeled. |
| **What else is progressing?** | Achievement flags, museum counts, learned recipes, travel unlocks and lifetime shipping/crafting totals. |
| **What do I need later?** | An offline reference for altar offerings, town attractions and ocean seed recipes. |

**Local by design.** Your save stays on your computer. Generating the dashboard needs only Python’s standard library; there is no account, hosted backend, runtime package install or analytics. Optional source links open external websites when you click them.

## Quick start

**Requirements:** Python 3.10+ and Linux, including Steam Deck Desktop Mode. See [compatibility](#compatibility) for save-format support.

```sh
git clone https://github.com/keheliya/coral-ledger.git
cd coral-ledger
python3 update.py
xdg-open index.html
```

No Git? [Download the source ZIP](https://github.com/keheliya/coral-ledger/archive/refs/heads/main.zip), extract it, open a terminal in the extracted folder, then run the last two commands.

The default save location is Steam’s Coral Island Proton prefix, `World_0`. Coral Ledger picks the newest manual, midday or end-of-day gameplay save. If your installation is elsewhere:

```sh
python3 update.py --save-dir "/path/to/SaveGames/World_0"
# Or choose one particular save:
python3 update.py --save "/path/to/ManualSave0.sav"
```

**Play → save → run the updater → refresh the dashboard.** Unchanged saves are skipped. You can also [automate updates every five minutes](docs/usage.md#cron).

## Try it without a save

Want to see how it works first? After cloning or extracting the source:

```sh
python3 scripts/build_demo.py
xdg-open demo-output/index.html
```

This builds the same dashboard with a fictional farm and progress. It never reads a game save. Explore filters, change the planner’s date, or open a quest walkthrough.

## See it in action

### Plan a useful day

Find available fish with unfinished goals, then compare crops that can mature before the season ends. Weather and time controls let you explore another day’s possibilities.

![Day planner showing summer fishing priorities, available routes and crop profitability](docs/screenshots/planner.png)

### Get the next steps for a quest

Open **How to complete** for instructions, supplies and references. Guides distinguish verified steps, internal helper records and uncertain matches.

![Free the Water Giant walkthrough opened over the story dashboard, with ordered steps and a source link](docs/screenshots/quest-guide.png)

<details>
<summary><strong>See the story and achievements dashboard</strong></summary>

![Story and achievements page with active quest buttons and achievement progress](docs/screenshots/story.png)

Saved completion flags remain visible even when a counter disagrees with observed progress.

</details>

## Compatibility

| Area | Current support |
| --- | --- |
| Operating system | Linux / Steam Deck. Native Windows and macOS execution are not supported yet; the updater uses Linux file locking. |
| Save format | **252**. Unsupported formats fail before replacing your current dashboard. |
| Game installation | The default path targets Steam/Proton. Other save locations can be selected with `--save-dir` or `--save`. |
| Reference data | Cached game data and guides from December 10, 2026. Later game updates can change requirements. |
| Multiplayer | Not validated. The project currently follows one world’s saved progress. |

A saved catch does not establish what is in your backpack now. Fishing-area access, equipment and Steam account unlocks are not inferred. Crop profits use base-quality direct sales without fertilizer, mastery bonuses or artisan processing. The planner and guides explain these limits in context.

## Does it change my save?

**No.** Coral Ledger reads the file and writes its own HTML/JSON output. It does not edit your save or inject anything into the game.

Updates are built separately before publication. Incomplete, changing or unsupported saves leave the previous dashboard available. Generated snapshots and source saves are excluded from Git by default.

## Help make it better

Found a missing quest, an incorrect fish window, or a different save layout? [Open an issue](https://github.com/keheliya/coral-ledger/issues/new/choose). Include your game version, platform and the specific mismatch. **Please don’t attach your full save or unredacted personal data to a public issue.**

Contributions that make the biggest difference:

- Verified quest instructions with source links.
- Save-format compatibility and portable installation.
- Better accessibility and Steam Deck usability.
- Reproducible tests using fictional or sanitized fixtures.

See [CONTRIBUTING.md](CONTRIBUTING.md) for development and screenshot instructions, and [the architecture guide](docs/architecture.md) for the repository layout. If Coral Ledger earns a place in your daily routine, a star helps other players find it.

## Credits

Coral Ledger is an unofficial community companion for [Coral Island by Stairway Games](https://store.steampowered.com/app/1158160/Coral_Island/). It is not affiliated with or endorsed by the game’s developers or publishers.

Reference data comes from [Coral Guide](https://coral.guide/) and its [extracted game-data project](https://github.com/koenigderluegner/coral-island-guide). Walkthroughs link their wiki and guide sources individually. See [reference-sources.json](data/reference/reference-sources.json) for provenance. Third-party game data and trademarks remain with their respective owners.

[Advanced usage & scheduling](docs/usage.md) · [Contributor guide](CONTRIBUTING.md) · [Issues](https://github.com/keheliya/coral-ledger/issues)
