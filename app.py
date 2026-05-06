from flask import Flask, render_template, request, Response
import sqlite3
import json
import os
import cv2
import time
import threading

from backend.detector import detect_plate
from backend.ocr import read_plate
from backend.validator import validate_plate
from backend.db import init_db, insert_plate

# 🔹 App setup
app = Flask(__name__)

PLATES_FOLDER = "static/plates"
VEHICLES_FOLDER = "static/vehicles"

os.makedirs(PLATES_FOLDER, exist_ok=True)
os.makedirs(VEHICLES_FOLDER, exist_ok=True)

BLACKLIST = ["MH12DM1662", "TN09AB1234"]

# 🔹 Initialize DB
init_db()


# 🔹 Fetch data (with search)
def get_data(search_query=None):
    conn = sqlite3.connect("plates.db")
    cursor = conn.cursor()

    if search_query:
        cursor.execute("""
            SELECT * FROM plates 
            WHERE plate_number LIKE ? OR timestamp LIKE ?
            ORDER BY timestamp DESC
        """, ('%' + search_query + '%', '%' + search_query + '%'))
    else:
        cursor.execute("SELECT * FROM plates ORDER BY timestamp DESC")

    data = cursor.fetchall()
    conn.close()
    return data


def get_today_count():
    conn = sqlite3.connect("plates.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM plates
        WHERE DATE(timestamp) = DATE('now')
    """)

    count = cursor.fetchone()[0]
    conn.close()
    return count


# 🔥 AUTO CAMERA / VIDEO PROCESSING
def process_camera():
    # 👉 Change this:
    # 0 = webcam
    # OR use video file like "traffic.mp4"
    cap = cv2.VideoCapture("C:\\Users\\MANOJ\\Downloads\\carvideo.mp4")

    if not cap.isOpened():
        print("❌ Cannot open camera/video")
        return

    saved = set()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        boxes = detect_plate(frame)

        for (x1, y1, x2, y2) in boxes:

            # 🔲 Draw bounding box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            plate_img = frame[y1:y2, x1:x2]

            if plate_img.size == 0:
                continue

            # 🔤 OCR
            text = read_plate(plate_img)

            if text:
                text = text.upper().strip()

            # 🔥 Skip validation for now (can add later)
            if text and text not in saved:
                saved.add(text)

                if text in BLACKLIST:
                    print("🚨 ALERT:", text)

                timestamp = int(time.time())

                # 🔤 Draw text
                cv2.putText(frame, text, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                # 🟢 Save plate image
                plate_filename = f"{text}_{timestamp}.jpg"
                plate_path = os.path.join(PLATES_FOLDER, plate_filename)
                cv2.imwrite(plate_path, plate_img)

                # 🔵 Save full vehicle image (ANNOTATED)
                vehicle_filename = f"{text}_{timestamp}.jpg"
                vehicle_path = os.path.join(VEHICLES_FOLDER, vehicle_filename)
                cv2.imwrite(vehicle_path, frame)

                # 🟣 Save merged image (plate + vehicle combined)
                merged_filename = f"{text}_{timestamp}_merged.jpg"
                merged_path = os.path.join(PLATES_FOLDER, merged_filename)

                # Create merged image (stack plate above vehicle)
                def merge_overlay(vehicle_img, plate_img):
                    plate_resized = cv2.resize(plate_img, (200, 80))
                    vehicle_img[10:10+plate_resized.shape[0], 10:10+plate_resized.shape[1]] = plate_resized
                    return vehicle_img

                merged_img = merge_overlay(frame, plate_img)
                cv2.imwrite(merged_path, merged_img)

                print("✅ Detected:", text)

                # 💾 Save to DB
                insert_plate(text, 0.9, plate_path, vehicle_path, merged_path)

        # 🔴 Note: cv2.imshow() removed - not supported in web server environment
        # Video is streamed through /video_feed endpoint instead

    cap.release()
    cv2.destroyAllWindows()


def gen_frames():
    cap = cv2.VideoCapture(0)  # 0 = laptop camera

    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            # 🔍 Detect plates
            boxes = detect_plate(frame)

            for (x1, y1, x2, y2) in boxes:
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

                plate_img = frame[y1:y2, x1:x2]
                text = read_plate(plate_img)

                if text:
                    text = text.upper().strip()
                    cv2.putText(frame, text, (x1, y1-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,255), 2)

            # Convert frame
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# 🔹 App routes
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/dashboard")
def dashboard():
    data = get_data()
    today = get_today_count()
    return render_template("dashboard.html", data=data, today=today)


@app.route("/vehicles")
def vehicles():
    data = get_data()
    return render_template("vehicle.html", data=data)


@app.route("/alerts")
def alerts():
    return render_template("alerts.html")


@app.route("/live")
def live():
    return render_template("live.html")


# 🔹 API ENDPOINTS FOR DASHBOARD
@app.route("/api/latest-detection", methods=["GET"])
def api_latest_detection():
    """Get latest plate detection data"""
    data = get_data(None)
    
    if data:
        row = data[0]
        return json.dumps({
            "id": row[0],
            "plate": row[1],
            "confidence": row[2],
            "plate_image": row[3],
            "vehicle_image": row[4],
            "merged_image": row[5],
            "timestamp": row[6],
            "status": "Normal" if row[1] not in BLACKLIST else "STOLEN"
        })
    
    return json.dumps({"error": "No detections yet"})


@app.route("/api/detections", methods=["GET"])
def api_detections():
    """Get detection history (last 20)"""
    data = get_data(None)[:20]
    
    detections = []
    for row in data:
        detections.append({
            "plate": row[1],
            "confidence": row[2],
            "timestamp": row[6],
            "status": "STOLEN" if row[1] in BLACKLIST else "Normal"
        })
    
    return json.dumps(detections)


@app.route("/api/check-alert/<plate>", methods=["GET"])
def api_check_alert(plate):
    """Check if plate is in blacklist"""
    is_stolen = plate.replace(" ", "").upper() in BLACKLIST
    return json.dumps({"plate": plate, "stolen": is_stolen})


# 🔹 Run app + background camera
if __name__ == "__main__":
    # 🔥 Run detection in background
    threading.Thread(target=process_camera, daemon=True).start()

    app.run(debug=False, host="127.0.0.1", port=5000)