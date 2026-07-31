from database.connection import get_connection


def submit_feedback(username, message):

    if not message or not message.strip():
        return False, "Feedback message cannot be empty."

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO feedback (username, message)
        VALUES (?, ?)
    """, (username, message.strip()))

    conn.commit()
    conn.close()

    return True, None


def get_all_feedback(limit=100):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, message, created_at
        FROM feedback
        ORDER BY created_at DESC
        LIMIT ?
    """, (limit,))

    rows = cursor.fetchall()

    conn.close()

    return rows
