# YOLOv8 Number Plate Detection

This project detects vehicle number plates using YOLOv8.

## Features
- Real-time detection
- Works on images and videos
- Custom trained dataset (Indian plates)

## Model
- YOLOv8n
- Trained on ~500+ images

## How to Run

### Train
yolo detect train data=data.yaml model=yolov8n.pt epochs=50 batch=16 imgsz=640

### Predict (Image)
yolo detect predict model=runs/detect/baseline/weights/best.pt source=dataset/val/images

### Predict (Video)
yolo detect predict model=runs/detect/baseline/weights/best.pt source=carvideo.mp4
# 🚗 ANPR System (YOLOv8 + OCR)

## Features
- Number Plate Detection (YOLOv8)
- OCR Recognition (EasyOCR)
- Plate Validation
- SQLite Database Storage
- Duplicate Filtering Logic

## Tech Stack
- Python
- OpenCV
- YOLOv8
- EasyOCR
- SQLite
## Features
- Real-time vehicle detection
- Number plate extraction
- OCR support
- Dashboard monitoring
- Hyperparameter tuning
- CSV database logging

## Run
python main.py
