import random, pathlib

root = pathlib.Path("Dataset/Russian-Vehicles-CVAT/obj_train_data/Dataset").resolve();
random.seed(0);
tr, va = [], []
for d in sorted(p for p in root.iterdir() if p.is_dir()):
    imgs = sorted(f for f in d.iterdir() if f.suffix.lower() in {".jpg", ".jpeg", ".png"})
    random.shuffle(imgs)
    k = max(1, len(imgs) // 5)
    va += imgs[:k]; tr += imgs[k:]
pathlib.Path("Dataset/train_split.txt").write_text("\n".join("./" + f.relative_to(root.parent.parent.parent).as_posix() for f in tr) + "\n");
pathlib.Path("Dataset/val_split.txt").write_text("\n".join("./" + f.relative_to(root.parent.parent.parent).as_posix() for f in va) + "\n");
print("train:", len(tr), "val:", len(va));