from ultralytics import YOLO

model = YOLO("runs/detect/baseline2/weights/best.pt")

def detect_plate(frame):
    results = model(frame)   # ✅ THIS WAS MISSING

    boxes = []

    for r in results:
        if r.boxes is None:
            continue

        for box in r.boxes.xyxy:
            x1, y1, x2, y2 = map(int, box.tolist())
            boxes.append((x1, y1, x2, y2))

    return boxes