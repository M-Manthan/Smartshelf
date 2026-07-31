import bcrypt
import secrets
from datetime import datetime, timedelta

from database.connection import get_connection


def user_count():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]

    conn.close()

    return count


def create_user(username, password, role="admin", email=None, phone=None):
    """
    Creates a new user with a securely hashed password.
    Returns (True, None) on success, (False, error_message) on failure.
    """

    username = username.strip()
    email = email.strip() if email else None
    phone = phone.strip() if phone else None

    if not username or not password:
        return False, "Username and password are required."

    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    if not email:
        return False, "Email is required (used for password recovery)."

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO users (username, password_hash, role, email, phone)
            VALUES (?, ?, ?, ?, ?)
        """, (username, password_hash.decode("utf-8"), role, email, phone))

        conn.commit()
        return True, None

    except Exception:
        return False, "That username is already taken."

    finally:
        conn.close()


def verify_user(username, password):
    """
    Checks credentials against the stored hash.
    Returns the user record (as a dict) on success, or None on failure.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, username, password_hash, role, email, phone FROM users WHERE username = ?",
        (username.strip(),)
    )
    row = cursor.fetchone()

    conn.close()

    if row is None:
        return None

    stored_hash = row["password_hash"].encode("utf-8")

    if bcrypt.checkpw(password.encode("utf-8"), stored_hash):
        return {
            "id": row["id"],
            "username": row["username"],
            "role": row["role"],
            "email": row["email"],
            "phone": row["phone"]
        }

    return None


def get_user_by_username(username):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, username, role, email, phone FROM users WHERE username = ?",
        (username.strip(),)
    )
    row = cursor.fetchone()

    conn.close()

    return dict(row) if row else None


def update_last_login(username):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE username = ?",
        (username.strip(),)
    )

    conn.commit()
    conn.close()


def get_all_users():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, role, email, phone, last_login, created_at
        FROM users
        ORDER BY created_at DESC
    """)
    rows = cursor.fetchall()

    conn.close()

    return rows


def change_password(username, current_password, new_password):
    """
    Changes a password for a logged-in user. Requires the CURRENT
    password to be supplied and verified first — this prevents
    anyone with just an open/hijacked session from silently taking
    over the account without re-proving they know the password.
    """

    user = verify_user(username, current_password)

    if user is None:
        return False, "Current password is incorrect."

    if len(new_password) < 6:
        return False, "New password must be at least 6 characters."

    password_hash = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt())

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET password_hash = ? WHERE username = ?",
        (password_hash.decode("utf-8"), username.strip())
    )

    conn.commit()
    conn.close()

    return True, None


# ==================================================================
# Password reset via emailed OTP (for when a user is NOT logged in
# and has forgotten their password)
# ==================================================================

OTP_VALIDITY_MINUTES = 10


def generate_otp(username):
    """
    Generates a 6-digit OTP for the given username, stores a hash of
    it (never the raw code) with a 10-minute expiry, and returns the
    raw code so the caller can send/display it. Returns None if the
    username doesn't exist.
    """

    user = get_user_by_username(username)

    if user is None:
        return None

    otp_code = f"{secrets.randbelow(1000000):06d}"
    otp_hash = bcrypt.hashpw(otp_code.encode("utf-8"), bcrypt.gensalt())
    expires_at = datetime.now() + timedelta(minutes=OTP_VALIDITY_MINUTES)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO password_reset_otps (username, otp_hash, expires_at)
        VALUES (?, ?, ?)
    """, (username.strip(), otp_hash.decode("utf-8"), expires_at.strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()

    return otp_code


def verify_otp(username, otp_code):
    """
    Checks the OTP against the most recent unused, unexpired code for
    this username. On success, marks it as used and returns True.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, otp_hash, expires_at FROM password_reset_otps
        WHERE username = ? AND used = 0
        ORDER BY created_at DESC
        LIMIT 1
    """, (username.strip(),))

    row = cursor.fetchone()

    if row is None:
        conn.close()
        return False

    expires_at = datetime.strptime(row["expires_at"], "%Y-%m-%d %H:%M:%S")

    if datetime.now() > expires_at:
        conn.close()
        return False

    stored_hash = row["otp_hash"].encode("utf-8")

    if not bcrypt.checkpw(otp_code.encode("utf-8"), stored_hash):
        conn.close()
        return False

    cursor.execute(
        "UPDATE password_reset_otps SET used = 1 WHERE id = ?",
        (row["id"],)
    )
    conn.commit()
    conn.close()

    return True


def reset_password_with_otp(username, otp_code, new_password):
    """
    Verifies the OTP, then sets a new password if valid.
    Returns (True, None) on success, (False, error_message) on failure.
    """

    if len(new_password) < 6:
        return False, "New password must be at least 6 characters."

    if not verify_otp(username, otp_code):
        return False, "Invalid or expired verification code."

    password_hash = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt())

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET password_hash = ? WHERE username = ?",
        (password_hash.decode("utf-8"), username.strip())
    )

    conn.commit()
    conn.close()

    return True, None
