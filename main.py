import cv2
import time
from backend.detector import detect_plate
from backend.ocr import read_plate
from backend.validator import validate_plate
from backend.db import init_db, insert_plate

# 🔹 Initialize database
init_db()

# 🔹 Memory for duplicate control
last_seen = {}
saved_plates = set()   # prevents immediate duplicate spam

def should_save(plate):
    now = time.time()

    # 🔸 If seen recently → skip
    if plate in last_seen:
        if now - last_seen[plate] < 20:  # 20 sec cooldown (adjust if needed)
            return False

    last_seen[plate] = now
    return True


cap = cv2.VideoCapture("carvideo.mp4")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    boxes = detect_plate(frame)

    for (x1, y1, x2, y2) in boxes:
        plate_img = frame[y1:y2, x1:x2]

        text = read_plate(plate_img)

        if text and validate_plate(text):

            # 🔹 Save logic (clean + controlled)
            if text not in saved_plates or should_save(text):
                insert_plate(text, confidence=0.9)
                saved_plates.add(text)
                print(f"Saved: {text}")

            # 🔹 Draw text
            cv2.putText(
                frame, text, (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2
            )

        # 🔹 Draw bounding box
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

    cv2.imshow("ANPR Backend", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()