import sqlite3
import os

# This looks for the database in a folder named 'database' inside your project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, 'database')
DB_PATH = os.path.join(DB_DIR, 'hospital.db')

def update_users():
    # Create the 'database' folder if it doesn't exist
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        print(f"Created directory: {DB_DIR}")

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Add 'role' column to users table
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'Receptionist'")
            print("✅ Role column added successfully!")
        except sqlite3.OperationalError:
            print("ℹ️ Role column already exists.")

        # Set an existing user as Admin for testing
        cursor.execute("UPDATE users SET role = 'Admin' WHERE username = 'admin'")
        
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    update_users()