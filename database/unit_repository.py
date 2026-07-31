from database.connection import get_connection


def add_unit(name, symbol, description=""):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO units(name, symbol, description)
            VALUES (?, ?, ?)
        """, (name, symbol, description))

        conn.commit()
        return True

    except Exception as e:
        print(e)
        return False

    finally:
        conn.close()


def get_units(active_only=True):
    conn = get_connection()
    cursor = conn.cursor()

    if active_only:
        cursor.execute("""
            SELECT *
            FROM units
            WHERE is_active = 1
            ORDER BY name
        """)
    else:
        cursor.execute("""
            SELECT *
            FROM units
            ORDER BY name
        """)

    units = cursor.fetchall()

    conn.close()

    return units


def archive_unit(unit_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE units
        SET is_active = 0
        WHERE id = ?
    """, (unit_id,))

    conn.commit()
    conn.close()


def restore_unit(unit_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE units
        SET is_active = 1
        WHERE id = ?
    """, (unit_id,))

    conn.commit()
    conn.close()