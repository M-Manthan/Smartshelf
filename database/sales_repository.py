from datetime import datetime, timedelta

from database.connection import get_connection
from database.product_repository import adjust_stock, get_product_by_id


def record_sale(product_id, quantity, unit_price, sale_date=None):
    """
    Records a sale and deducts the sold quantity from stock.
    Returns (True, None) on success, or (False, error_message) on failure.
    """

    product = get_product_by_id(product_id)

    if product is None:
        return False, "Product not found."

    if quantity <= 0:
        return False, "Quantity must be greater than zero."

    if product["quantity"] < quantity:
        return False, f"Not enough stock. Only {product['quantity']} available."

    if sale_date is None:
        sale_date = datetime.now().strftime("%Y-%m-%d")

    total_amount = round(quantity * unit_price, 2)

    stock_deducted = adjust_stock(product_id, -quantity)

    if not stock_deducted:
        return False, "Failed to deduct stock."

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sales (product_id, quantity, unit_price, total_amount, sale_date)
        VALUES (?, ?, ?, ?, ?)
    """, (product_id, quantity, unit_price, total_amount, sale_date))

    conn.commit()
    conn.close()

    return True, None


def get_recent_sales(limit=10):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.id,
            s.quantity,
            s.unit_price,
            s.total_amount,
            s.sale_date,
            s.created_at,
            p.name AS product_name
        FROM sales s
        JOIN products p ON s.product_id = p.id
        ORDER BY s.created_at DESC
        LIMIT ?
    """, (limit,))

    sales = cursor.fetchall()

    conn.close()

    return sales


def get_today_summary():

    today = datetime.now().strftime("%Y-%m-%d")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COALESCE(SUM(total_amount), 0) AS revenue,
            COALESCE(SUM(quantity), 0) AS units_sold,
            COUNT(*) AS transactions
        FROM sales
        WHERE sale_date = ?
    """, (today,))

    row = cursor.fetchone()

    conn.close()

    return {
        "revenue": row["revenue"],
        "units_sold": row["units_sold"],
        "transactions": row["transactions"]
    }


def get_revenue_change_percent():
    """
    Compares today's revenue to yesterday's. Returns (percent, positive_bool).
    """

    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COALESCE(SUM(total_amount), 0) FROM sales WHERE sale_date = ?",
        (today,)
    )
    today_revenue = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COALESCE(SUM(total_amount), 0) FROM sales WHERE sale_date = ?",
        (yesterday,)
    )
    yesterday_revenue = cursor.fetchone()[0]

    conn.close()

    if yesterday_revenue == 0:
        if today_revenue == 0:
            return 0.0, True
        return 100.0, True

    change = ((today_revenue - yesterday_revenue) / yesterday_revenue) * 100

    return round(abs(change), 1), change >= 0


def get_weekly_sales():
    """
    Returns (day_labels, revenue_totals) for the last 7 days,
    oldest first, for use in the dashboard chart.
    """

    conn = get_connection()
    cursor = conn.cursor()

    days = []
    totals = []

    for i in range(6, -1, -1):
        day = datetime.now() - timedelta(days=i)
        day_str = day.strftime("%Y-%m-%d")

        cursor.execute(
            "SELECT COALESCE(SUM(total_amount), 0) FROM sales WHERE sale_date = ?",
            (day_str,)
        )
        total = cursor.fetchone()[0]

        days.append(day.strftime("%a"))
        totals.append(total)

    conn.close()

    return days, totals


def get_top_selling_products(limit=5):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            p.name,
            SUM(s.quantity) AS total_units,
            SUM(s.total_amount) AS total_revenue
        FROM sales s
        JOIN products p ON s.product_id = p.id
        GROUP BY s.product_id
        ORDER BY total_units DESC
        LIMIT ?
    """, (limit,))

    results = cursor.fetchall()

    conn.close()

    return results
