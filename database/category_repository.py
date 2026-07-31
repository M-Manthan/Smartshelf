from database.connection import get_connection


def add_category(name, description=""):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO categories(name, description)
            VALUES (?, ?)
        """, (name, description))

        conn.commit()
        return True

    except Exception as e:
        print(f"Error: {e}")
        return False

    finally:
        conn.close()


def get_categories(active_only=True):
    conn = get_connection()
    cursor = conn.cursor()

    if active_only:
        cursor.execute("""
            SELECT *
            FROM categories
            WHERE is_active = 1
            ORDER BY name
        """)
    else:
        cursor.execute("""
            SELECT *
            FROM categories
            ORDER BY name
        """)

    categories = cursor.fetchall()

    conn.close()

    return categories


def archive_category(category_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE categories
        SET is_active = 0
        WHERE id = ?
    """, (category_id,))

    conn.commit()
    conn.close()


def restore_category(category_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE categories
        SET is_active = 1
        WHERE id = ?
    """, (category_id,))

    conn.commit()
    conn.close()