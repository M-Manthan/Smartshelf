import secrets

from database.connection import get_connection


DEFAULTS = {
    "store_name": "My Store",
    "store_contact": "",
    "currency_symbol": "₹",
    "low_stock_threshold": "5"
}


def get_all_settings():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT key, value FROM settings")
    rows = cursor.fetchall()

    conn.close()

    settings = {row["key"]: row["value"] for row in rows}

    for key, default_value in DEFAULTS.items():
        settings.setdefault(key, default_value)

    return settings


def get_setting(key):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = cursor.fetchone()

    conn.close()

    if row is None:
        return DEFAULTS.get(key)

    return row["value"]


def set_setting(key, value):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO settings (key, value)
        VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
    """, (key, value))

    conn.commit()
    conn.close()


def set_settings(settings_dict):

    conn = get_connection()
    cursor = conn.cursor()

    for key, value in settings_dict.items():
        cursor.execute("""
            INSERT INTO settings (key, value)
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """, (key, value))

    conn.commit()
    conn.close()


def get_or_create_api_key():
    """
    Returns the current API key used by external integrations
    (e.g. a partner app querying product availability).
    Generates one on first use.
    """

    existing = get_setting("api_key")

    if existing:
        return existing

    new_key = secrets.token_urlsafe(32)
    set_setting("api_key", new_key)

    return new_key


def regenerate_api_key():

    new_key = secrets.token_urlsafe(32)
    set_setting("api_key", new_key)

    return new_key
