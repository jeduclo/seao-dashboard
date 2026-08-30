"""
copy_exports.py
---------------
Copies JSON exports from pipeline/exports/ to dashboard/public/data/.
Run after 02_analyse.py (and after 03_forecast.py in Module 3).
"""

import shutil
from pathlib import Path

SRC  = Path(__file__).parent / "exports"
DEST = Path(__file__).parent.parent / "dashboard" / "public" / "data"
DEST.mkdir(parents=True, exist_ok=True)

copied = 0
for f in SRC.glob("*.json"):
    shutil.copy2(f, DEST / f.name)
    print(f"   📋 {f.name} → dashboard/public/data/")
    copied += 1

print(f"\n✅ {copied} files copied to dashboard/public/data/")