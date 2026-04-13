from flask import Flask, render_template, request, redirect, flash
from werkzeug.utils import secure_filename
import sqlite3
import os
import cv2
import time

from backend.detector import detect_plate
from backend.ocr import read_plate
from backend.validator import validate_plate
from backend.db import init_db, insert_plate

app = Flask(__name__)
app.secret_key = os.urandom(24)

UPLOAD_FOLDER = "uploads"
PLATES_FOLDER = "static/plates"
ALLOWED_EXTENSIONS = {"mp4", "avi", "mov", "mkv"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PLATES_FOLDER, exist_ok=True)

# 🔹 Initialize DB
init_db()


def get_data():
    conn = sqlite3.connect("plates.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM plates ORDER BY timestamp DESC")
    data = cursor.fetchall()

    conn.close()
    return data


# 🔥 NEW: Video processing function
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def process_video(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        cap.release()
        return False

    saved = set()
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1
        boxes = detect_plate(frame)

        for (x1, y1, x2, y2) in boxes:
            plate_img = frame[y1:y2, x1:x2]
            text = read_plate(plate_img)

            if text and validate_plate(text):
                if text not in saved:
                    insert_plate(text, confidence=0.9)
                    saved.add(text)

                    filename = f"{PLATES_FOLDER}/{text}_{int(time.time())}.jpg"
                    cv2.imwrite(filename, plate_img)

    cap.release()
    return frame_count > 0


# 🔹 Home + Upload
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "video" not in request.files:
            flash("No video file part in the request.", "error")
            return redirect("/")

        file = request.files["video"]

        if file.filename == "":
            flash("Please select a video file to upload.", "error")
            return redirect("/")

        if not allowed_file(file.filename):
            flash("Unsupported file type. Upload .mp4, .avi, .mov or .mkv.", "error")
            return redirect("/")

        filename = secure_filename(file.filename)
        path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(path)

        if not process_video(path):
            flash("Unable to open or process the uploaded video file.", "error")
        else:
            flash("Video uploaded and processed successfully.", "success")

        return redirect("/")

    data = get_data()
    return render_template("index.html", data=data)


if __name__ == "__main__":
    app.run(debug=True)