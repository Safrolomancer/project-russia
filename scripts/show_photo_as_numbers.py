from pathlib import Path

import numpy as np
from PIL import Image

path = Path(__file__).resolve().parent.parent / "data/training_dataset_v7/images/train/APC1.jpg"

img = Image.open(path).convert("RGB")
arr = np.array(img)

print("shape:", arr.shape)
print("dtype:", arr.dtype)
print("min/max:", arr.min(), arr.max())
print("pixel [0,0]:", arr[0, 0])
