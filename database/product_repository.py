from database.connection import get_connection


def add_product(
    sku,
    barcode,
    name,
    category_id,
    unit_id,
    brand,
    purchase_price,
    selling_price,
    quantity,
    min_stock,
    max_stock,
    expiry_date
):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO products(

                sku,
                barcode,
                name,
                category_id,
                unit_id,
                brand,
                purchase_price,
                selling_price,
                quantity,
                min_stock,
                max_stock,
                expiry_date

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            sku,
            barcode,
            name,
            category_id,
            unit_id,
            brand,
            purchase_price,
            selling_price,
            quantity,
            min_stock,
            max_stock,
            expiry_date

        ))

        conn.commit()

        return True

    except Exception as e:

        print(f"Error: {e}")

        return False

    finally:

        conn.close()


def get_all_products(active_only=True):

    conn = get_connection()
    cursor = conn.cursor()

    where_clause = "WHERE p.is_active = 1" if active_only else ""

    cursor.execute(f"""

        SELECT

            p.id,

            p.sku,

            p.barcode,

            p.name,

            c.name AS category,

            u.name AS unit,

            p.brand,

            p.purchase_price,

            p.selling_price,

            p.quantity,

            p.min_stock,

            p.max_stock,

            p.expiry_date,

            p.is_active

        FROM products p

        JOIN categories c
        ON p.category_id = c.id

        JOIN units u
        ON p.unit_id = u.id

        {where_clause}

        ORDER BY p.name

    """)

    products = cursor.fetchall()

    conn.close()

    return products


def get_product_by_id(product_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT

            p.id,

            p.sku,

            p.barcode,

            p.name,

            p.category_id,

            p.unit_id,

            p.brand,

            p.purchase_price,

            p.selling_price,

            p.quantity,

            p.min_stock,

            p.max_stock,

            p.expiry_date

        FROM products p

        WHERE p.id = ?

    """, (product_id,))

    product = cursor.fetchone()

    conn.close()

    return product


def update_product(
    product_id,
    sku,
    barcode,
    name,
    category_id,
    unit_id,
    brand,
    purchase_price,
    selling_price,
    quantity,
    min_stock,
    max_stock,
    expiry_date
):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE products
            SET
                sku = ?,
                barcode = ?,
                name = ?,
                category_id = ?,
                unit_id = ?,
                brand = ?,
                purchase_price = ?,
                selling_price = ?,
                quantity = ?,
                min_stock = ?,
                max_stock = ?,
                expiry_date = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            sku,
            barcode,
            name,
            category_id,
            unit_id,
            brand,
            purchase_price,
            selling_price,
            quantity,
            min_stock,
            max_stock,
            expiry_date,
            product_id
        ))

        conn.commit()
        return True

    except Exception as e:
        print(f"Error: {e}")
        return False

    finally:
        conn.close()


def archive_product(product_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE products
        SET is_active = 0
        WHERE id = ?
    """, (product_id,))

    conn.commit()
    conn.close()


def restore_product(product_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE products
        SET is_active = 1
        WHERE id = ?
    """, (product_id,))

    conn.commit()
    conn.close()


def get_low_stock_products(limit=5):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT p.name, p.quantity, u.name AS unit
        FROM products p
        JOIN units u ON p.unit_id = u.id
        WHERE p.quantity <= p.min_stock
        AND p.is_active = 1
        ORDER BY p.quantity ASC
        LIMIT ?
    """, (limit,))

    results = cursor.fetchall()

    conn.close()

    return results


def adjust_stock(product_id, delta):
    """
    Adjusts a product's quantity by delta (positive to add stock,
    negative to deduct). Returns False if the adjustment would
    take stock below zero.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT quantity FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()

    if row is None:
        conn.close()
        return False

    new_quantity = row["quantity"] + delta

    if new_quantity < 0:
        conn.close()
        return False

    cursor.execute("""
        UPDATE products
        SET quantity = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (new_quantity, product_id))

    conn.commit()
    conn.close()

    return True


def search_product(keyword):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM products

        WHERE

        name LIKE ?

        OR sku LIKE ?

        OR barcode LIKE ?

    """, (

        f"%{keyword}%",

        f"%{keyword}%",

        f"%{keyword}%"

    ))

    products = cursor.fetchall()

    conn.close()

    return products