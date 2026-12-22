# Project Russia

YOLOv8 detector for three classes of Russian armoured vehicles:

| id | class |
|----|-------|
| 0 | Infantry Fighting Vehicles (IFV) |
| 1 | Tanks |
| 2 | Armoured Personnel Carriers (APC) |

## Structure

```
data/
  source_photos/original/     first photos: APC, IFV, Tanks + Background (COCO cars/trucks, no labels)
  source_photos/added_later/  photos added later: APC, IFV, Tanks
  training_dataset_v7/        training set built from source_photos/ (images/, labels/, data.yaml)
  test_photos/                photos the model has never seen
scripts/
  build_training_dataset.py      builds training_dataset_v7 (splits collages into frames, train/val 75/25)
  download_background_photos.py  downloads background images from COCO
  rename_new_photos.py           renames photos in data/new_photos to continue the numbering
  show_photo_as_numbers.py       loads one image as a numpy array
train_model.py                   trains the model
training_results/                v4 and v7 results, the trained model is weights/best.pt (not in git)
```

Photos, weights and `training_results/` are not stored in the repository. Labels (`.txt`, YOLO format) are.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python scripts/build_training_dataset.py --dry   # show what would be built
python scripts/build_training_dataset.py         # build data/training_dataset_v7 (stops if it already exists)
python train_model.py                            # train, results go to training_results/v7
yolo predict model=training_results/v7/weights/best.pt source=data/test_photos
```
