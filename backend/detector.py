from ultralytics import YOLO

# Load model once (global)
model = YOLO("runs/detect/baseline2/weights/best.pt")


def detect_plate(frame):
    """
    Detect number plates in a frame using YOLO model.

    Args:
        frame (numpy array): Input image/frame

    Returns:
        list: List of bounding boxes [(x1, y1, x2, y2)]
    """
    results = model(frame)

    boxes = []

    for r in results:
        if r.boxes is None:
            continue

        for box in r.boxes.xyxy:
            x1, y1, x2, y2 = map(int, box.tolist())
            boxes.append((x1, y1, x2, y2))

    return boxes