import csv
from datetime import datetime

seen_plates = set()

def save_plate(text):
    if text in seen_plates:
        return  # skip duplicate

    seen_plates.add(text)

    with open("plates.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([text, datetime.now()])