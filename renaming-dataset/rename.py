from pathlib import Path

FOLDER = "/Users/matvii/Desktop/Project Russia/Dataset/Russian-Vehicles-CVAT/obj_train_data/Dataset/Background"
NAME = "background"
START = 1
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".heic"}

folder = Path(FOLDER)

# taking photos
photos = []
for f in folder.iterdir():
    if f.suffix.lower() in EXTENSIONS:
        photos.append(f)

# sort by name
photos = sorted(photos)

temp = []
i = 0
for f in photos:
    temp_path = folder / f"__tmp_{i}{f.suffix.lower()}"
    f.rename(temp_path)
    temp.append(temp_path)
    i += 1

# rename
number = START
for f in temp:
    new_path = folder / f"{NAME}{number}{f.suffix}"
    f.rename(new_path)
    number += 1

print(f"Renamed: {len(temp)} into: {folder}")
