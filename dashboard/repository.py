from database.connection import get_connection


def total_products():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM products
        WHERE is_active = 1
    """)

    count = cursor.fetchone()[0]

    conn.close()

    return count


def low_stock_products():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM products
        WHERE quantity <= min_stock
        AND is_active = 1
    """)

    count = cursor.fetchone()[0]

    conn.close()

    return count


def total_categories():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM categories
        WHERE is_active = 1
    """)

    count = cursor.fetchone()[0]

    conn.close()

    return count