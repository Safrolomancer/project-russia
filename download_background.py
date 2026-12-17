import os, shutil, pathlib
CACHE = pathlib.Path("cache_fiftyone").resolve()
os.environ["FIFTYONE_DATASET_ZOO_DIR"] = str(CACHE / "zoo")
os.environ["FIFTYONE_DEFAULT_DATASET_DIR"] = str(CACHE / "datasets")
os.environ["FIFTYONE_DATABASE_DIR"] = str(CACHE / "db")
import fiftyone.zoo as foz

# all settings are from here 
CLASSES = ["car", "truck"]   
COUNT = 90                  
SEED = 0                     
OUT = "Dataset/Russian-Vehicles-CVAT/obj_train_data/Dataset/Background"
#to here

ds = foz.load_zoo_dataset(
    "coco-2017", split="validation", label_types=["detections"],
    classes=CLASSES, max_samples=COUNT, shuffle=True, seed=SEED,
)
out = pathlib.Path(OUT)
out.mkdir(parents=True, exist_ok=True)
n = 0
for s in ds:
    dst = out / pathlib.Path(s.filepath).name
    if not dst.exists():
        shutil.copy(s.filepath, dst)
        n += 1
print("copied:", n, "->", out)

shutil.rmtree(CACHE, ignore_errors=True)
print("cache removed")