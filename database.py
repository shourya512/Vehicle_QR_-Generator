import sqlite3
import os

# -----------------------------
# DATABASE INITIALIZATION
# -----------------------------
def create_tables():
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    
    # VEHICLE TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            id TEXT PRIMARY KEY,
            chassis TEXT,
            engine TEXT,
            registration TEXT,
            make_year TEXT,
            model TEXT,
            file_no TEXT,
            seizing_date TEXT
        )
    """)
    
    # USERS TABLE (Explicit Column Order)
    # id(0), email(1), phone(2), password(3), role(4)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE COLLATE NOCASE,
            phone TEXT,
            password TEXT,
            role TEXT DEFAULT 'Staff'
        )
    """)
    
    # FORCE ADMIN CREATION
    # This ensures admin@system.com always exists with role 'Admin'
    admin_email = "admin@system.com"
    admin_pass = "admin123"
    
    cursor.execute("SELECT * FROM users WHERE email = ?", (admin_email,))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (email, phone, password, role) VALUES (?, ?, ?, ?)",
            (admin_email, "0000000000", admin_pass, "Admin")
        )
    
    conn.commit()
    conn.close()

# -----------------------------
# VEHICLE OPERATIONS
# -----------------------------
def insert_vehicle(data):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO vehicles VALUES (?, ?, ?, ?, ?, ?, ?, ?)", data)
    conn.commit()
    conn.close()

def get_all_vehicles():
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vehicles")
    vehicles = cursor.fetchall()
    conn.close()
    return vehicles

def get_vehicle(search):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM vehicles
        WHERE chassis LIKE ? OR engine LIKE ? OR registration LIKE ? OR file_no LIKE ?
    """, (f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%"))
    vehicle = cursor.fetchone()
    conn.close()
    return vehicle

def get_vehicle_by_id(vehicle_id):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vehicles WHERE id=?", (vehicle_id,))
    vehicle = cursor.fetchone()
    conn.close()
    return vehicle

def update_vehicle(vehicle_id, data):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE vehicles 
        SET chassis=?, engine=?, registration=?, make_year=?, model=?, file_no=?, seizing_date=?
        WHERE id=?
    """, (*data, vehicle_id))
    conn.commit()
    conn.close()

def delete_vehicle(vehicle_id):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM vehicles WHERE id=?", (vehicle_id,))
    conn.commit()
    conn.close()

# -----------------------------
# USER & ANALYTICS
# -----------------------------
def create_user(email, phone, password, role='Staff'):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    # Using LOWER() to ensure email consistency
    cursor.execute(
        "INSERT INTO users (email, phone, password, role) VALUES (?, ?, ?, ?)",
        (email.lower().strip(), phone, password, role)
    )
    conn.commit()
    conn.close()

def login_user(email, password):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    # Using COLLATE NOCASE to be safe with user input
    cursor.execute("SELECT * FROM users WHERE email=? COLLATE NOCASE AND password=?", 
                   (email.lower().strip(), password))
    user = cursor.fetchone()
    conn.close()
    return user

def get_total_vehicles():
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM vehicles")
    total = cursor.fetchone()[0]
    conn.close()
    return total

def get_models_count():
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    cursor.execute("SELECT model, COUNT(*) FROM vehicles GROUP BY model")
    data = cursor.fetchall()
    conn.close()
    return data