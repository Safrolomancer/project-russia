import re
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / "testPhoto"
DATASET = Path(__file__).resolve().parent.parent / "Dataset"
NAME = "test"
START = 1
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".heic"}

folder = Path(FOLDER).resolve()
dataset = Path(DATASET).resolve()

# taking photos
photos = []
for f in folder.iterdir():
    if f.suffix.lower() in EXTENSIONS:
        photos.append(f)

# sort by name
photos = sorted(photos)

# find all existing NAME<number>  (all subfolders)
pattern = re.compile(rf"^{re.escape(NAME)}(\d+)$", re.IGNORECASE)
existing = {}  # lowercase stem -> path
max_number = 0
if dataset.exists():
    for f in dataset.rglob("*"):
        if not f.is_file() or f.parent.resolve() == folder:
            continue
        m = pattern.match(f.stem)
        if m:
            existing.setdefault(f.stem.lower(), f)
            max_number = max(max_number, int(m.group(1)))

first_number = max(START, max_number + 1)
print(f"Biggest {NAME} number in Dataset: {max_number}, starting from {first_number}")

# check every new name before touching any file
targets = []
number = first_number
for f in photos:
    new_name = f"{NAME}{number}{f.suffix.lower()}"
    stem = f"{NAME}{number}".lower()
    if stem in existing:
        print(f"Stop: {new_name} would clash with {existing[stem]}")
        print("Nothing was renamed.")
        sys.exit(1)
    targets.append(new_name)
    number += 1

temp = []
i = 0
for f in photos:
    temp_path = folder / f"__tmp_{i}{f.suffix.lower()}"
    f.rename(temp_path)
    temp.append(temp_path)
    i += 1

# rename
for f, new_name in zip(temp, targets):
    f.rename(folder / new_name)

if targets:
    print(f"Renamed: {len(temp)} into: {folder} ({targets[0]} ... {targets[-1]})")
else:
    print(f"No photos found in: {folder}")
