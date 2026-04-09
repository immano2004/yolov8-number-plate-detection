import sqlite3

def init_db():
    conn = sqlite3.connect("plates.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS plates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate_number TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        confidence REAL
    )
    """)

    conn.commit()
    conn.close()


def insert_plate(plate, confidence=0.0):
    conn = sqlite3.connect("plates.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO plates (plate_number, confidence) VALUES (?, ?)",
        (plate, confidence)
    )

    conn.commit()
    conn.close()