
import sqlite3
import bcrypt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "data" / "awareness.db"


def hash_password(password):
    password_bytes = password.encode("utf-8")
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(password, stored_hash):
    password_bytes = password.encode("utf-8")
    hash_bytes = stored_hash.encode("utf-8")

    return bcrypt.checkpw(password_bytes, hash_bytes)


def create_user(staff_id, full_name, password, role):

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    password_hash = hash_password(password)

    try:
        cursor.execute("""
            INSERT INTO users (staff_id, full_name, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (staff_id, full_name, password_hash, role))

        connection.commit()
        print(f"Account created: {staff_id}")

    except sqlite3.IntegrityError:
        print(f"Account already exists: {staff_id}")

    finally:
        connection.close()


def login(staff_id, password):

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT full_name, password_hash, role FROM users WHERE staff_id = ?",
        (staff_id,)
    )

    user = cursor.fetchone()
    connection.close()

    if user and verify_password(password, user[1]):
        return {
            "staff_id": staff_id,
            "full_name": user[0],
            "role": user[2]
        }

    return None



if __name__ == "__main__":

    print("\n===== LOGIN TESTING =====")

    # Test valid staff login
    staff = login("UGSTAFF001", "StaffDemo123!")

    if staff:
        print("Staff login successful:", staff["full_name"])
    else:
        print("Staff login failed")

    # Test invalid password
    invalid = login("UGSTAFF001", "WrongPassword123")

    if invalid:
        print("Security error: Incorrect password accepted!")
    else:
        print("Incorrect password rejected successfully!")

    # Test administrator login
    admin = login("UGADMIN001", "AdminDemo123!")

    if admin:
        print("Administrator login successful:", admin["full_name"])
    else:
        print("Administrator login failed")

