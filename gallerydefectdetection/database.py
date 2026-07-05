import sqlite3

def create_table():
    conn = sqlite3.connect("gallery.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS defects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_name TEXT,
            result TEXT
        )
    """)

    conn.commit()
    conn.close()

def insert_result(image_name, result):
    conn = sqlite3.connect("gallery.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO defects (image_name, result) VALUES (?, ?)",
        (image_name, result)
    )

    conn.commit()
    conn.close()