import sqlite3

# 🔹 Initialize database
def init_db():
    conn = sqlite3.connect("plates.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS plates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate_number TEXT,
        confidence REAL,
        plate_image TEXT,
        vehicle_image TEXT,
        merged_image TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("PRAGMA table_info(plates)")
    columns = [row[1] for row in cursor.fetchall()]
    if "merged_image" not in columns:
        cursor.execute("ALTER TABLE plates ADD COLUMN merged_image TEXT")

    conn.commit()
    conn.close()


# 🔹 Insert plate with all images
def insert_plate(plate_number, confidence, plate_img, vehicle_img, merged_img):
    conn = sqlite3.connect("plates.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO plates (plate_number, confidence, plate_image, vehicle_image, merged_image)
        VALUES (?, ?, ?, ?, ?)
    """, (plate_number, confidence, plate_img, vehicle_img, merged_img))

    conn.commit()
    conn.close()