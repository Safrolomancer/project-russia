from pathlib import Path

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent

model = YOLO("yolov8n.pt")
model.train(
    data=str(ROOT / "data/training_dataset_v7/data.yaml"),
    imgsz=1280,
    epochs=150,
    patience=30,
    batch=4,
    device="mps",
    project=str(ROOT / "training_results"),
    name="v7",
    plots=True,
)
