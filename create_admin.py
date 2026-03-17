import sqlite3

def create_admin_manual(email, phone, password):
    conn = sqlite3.connect("vehicles.db")
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (email, phone, password, role) VALUES (?, ?, ?, ?)",
            (email, phone, password, 'Admin')
        )
        conn.commit()
        print(f"✅ Admin user {email} created successfully!")
    except sqlite3.IntegrityError:
        print("❌ Error: This email is already registered.")
    finally:
        conn.close()

# CHANGE THESE VALUES TO YOUR PREFERRED ADMIN LOGIN
create_admin_manual("admin@system.com", "123456789", "admin123")