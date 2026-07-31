from dashboard.repository import (
    total_products,
    low_stock_products,
    total_categories
)
from database.sales_repository import get_today_summary, get_revenue_change_percent


def dashboard_stats():

    revenue_summary = get_today_summary()
    change_percent, is_positive = get_revenue_change_percent()

    return {

        "products": total_products(),

        "low_stock": low_stock_products(),

        "categories": total_categories(),

        "revenue_today": revenue_summary["revenue"],

        "revenue_change_percent": change_percent,

        "revenue_change_positive": is_positive

    }