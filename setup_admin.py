import sqlite3
import os

def force_fresh_admin():
    # Remove old DB to ensure new structure
    if os.path.exists("vehicles.db"):
        os.remove("vehicles.db")
        print("🗑️ Deleted old database.")

    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    
    # Create users table with Role at index 4
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            phone TEXT,
            password TEXT,
            role TEXT DEFAULT 'Staff'
        )
    """)
    
    # Insert the Admin
    cursor.execute(
        "INSERT INTO users (email, phone, password, role) VALUES (?, ?, ?, ?)",
        ("admin@system.com", "0000000000", "admin123", "Admin")
    )
    
    conn.commit()
    conn.close()
    print("✅ Fresh Database created with Admin: admin@system.com / admin123")

force_fresh_admin()

# --- EXECUTE ---
# You can change these details as needed
setup_admin_correctly("admin@system.com", "admin123")