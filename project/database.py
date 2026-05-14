import sqlite3

db = sqlite3.connect("booking.db")
sql = db.cursor()

sql.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT,
    phone TEXT,
    computer TEXT,
    day TEXT,
    time TEXT,
    status TEXT
)
""")

db.commit()