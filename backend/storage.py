import csv
from datetime import datetime

def save_plate(text):
    with open("plates.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([text, datetime.now()])