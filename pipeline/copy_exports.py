import shutil
from pathlib import Path

EXPORTS = Path(__file__).parent / "exports"
DEST    = Path(__file__).parent.parent / "dashboard" / "public" / "data"

DEST.mkdir(parents=True, exist_ok=True)
copied = 0
for f in EXPORTS.glob("*.json"):
    shutil.copy2(f, DEST / f.name)
    print(f"   📋 {f.name}")
    copied += 1

dest_summaries = DEST / "summaries"
dest_summaries.mkdir(exist_ok=True)
for f in (EXPORTS / "summaries").glob("*.json"):
    shutil.copy2(f, dest_summaries / f.name)
    print(f"   📋 summaries/{f.name}")
    copied += 1

print(f"\n✅ {copied} files copied to dashboard/public/data/")