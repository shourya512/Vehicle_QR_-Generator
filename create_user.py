import sqlite3

conn = sqlite3.connect("vehicles.db")
cursor = conn.cursor()

cursor.execute("""
INSERT INTO users (email, phone, password)
VALUES ('admin@gmail.com','9999999999','admin123')
""")

conn.commit()
conn.close()

print("Admin user created")