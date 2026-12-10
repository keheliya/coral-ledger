#!/usr/bin/env python3
"""Run Coral Ledger directly from a checkout; no installation required."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from coral_ledger.updater import main

if __name__ == "__main__":
    sys.exit(main())
