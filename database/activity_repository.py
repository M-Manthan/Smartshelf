from database.connection import get_connection


def log_activity(action, details="", level="info", username=None):
    """
    Records an event in the activity log.
    level: 'info' | 'warning' | 'error'
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO activity_log (username, action, details, level)
        VALUES (?, ?, ?, ?)
    """, (username, action, details, level))

    conn.commit()
    conn.close()


def get_recent_activity(limit=100, level=None, username=None):

    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM activity_log WHERE 1=1"
    params = []

    if level and level != "all":
        query += " AND level = ?"
        params.append(level)

    if username and username != "all":
        query += " AND username = ?"
        params.append(username)

    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)

    cursor.execute(query, params)
    rows = cursor.fetchall()

    conn.close()

    return rows


def get_activity_summary():
    """
    Returns quick counts for the monitoring dashboard:
    errors/warnings in the last 24h, and today's login activity.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM activity_log
        WHERE level = 'error' AND created_at >= datetime('now', '-1 day')
    """)
    errors_24h = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM activity_log
        WHERE level = 'warning' AND created_at >= datetime('now', '-1 day')
    """)
    warnings_24h = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM activity_log
        WHERE action = 'login_success' AND date(created_at) = date('now')
    """)
    logins_today = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM activity_log
        WHERE action = 'login_failed' AND date(created_at) = date('now')
    """)
    failed_logins_today = cursor.fetchone()[0]

    conn.close()

    return {
        "errors_24h": errors_24h,
        "warnings_24h": warnings_24h,
        "logins_today": logins_today,
        "failed_logins_today": failed_logins_today
    }


def get_distinct_usernames():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT username FROM activity_log
        WHERE username IS NOT NULL
        ORDER BY username
    """)
    rows = cursor.fetchall()

    conn.close()

    return [row["username"] for row in rows]
