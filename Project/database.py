import sqlite3

conn = sqlite3.connect("heartcare.db")
cursor = conn.cursor()

# NEW TABLE (WITH LIFESTYLE)
cursor.execute("""
CREATE TABLE predictions(
id INTEGER PRIMARY KEY AUTOINCREMENT,

age REAL,
gender REAL,
bp REAL,
cholesterol REAL,
heart_rate REAL,
bmi REAL,
diabetes REAL,
smoking REAL,

exercise INTEGER,
diet INTEGER,
alcohol INTEGER,
stress INTEGER,
sleep REAL,

risk TEXT
)
""")

# USERS TABLE
cursor.execute("""
CREATE TABLE users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT UNIQUE,
password TEXT
)
""")

conn.commit()
conn.close()

print("✅ New database created")
