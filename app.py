import streamlit as st

from components.sidebar import show_sidebar
from components.cards import stat_card
from components.ui import section_title, glass_panel
from components.charts import weekly_sales_chart
from components.table import recent_products
from components.landing import render_landing
from components.auth import render_auth_gate, is_authenticated, logout

from dashboard.service import dashboard_stats

from views import products as products_view
from views import categories as categories_view
from views import units as units_view
from views import sales as sales_view
from views import reports as reports_view
from views import settings as settings_view
from views import monitoring as monitoring_view

from database.sales_repository import get_weekly_sales
from database.product_repository import get_low_stock_products
from database.settings_repository import get_setting
from database.activity_repository import log_activity

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="SmartShelf",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# LOAD CSS
# ==========================================================

def load_css():
    with open("assets/style.css") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

load_css()

def safe_render(render_fn, page_name):
    """
    Runs a page's render function. If it raises, logs the error for
    the admin Monitoring page and shows a friendly message instead
    of a raw traceback.
    """
    try:
        render_fn()
    except Exception as e:
        log_activity(
            "page_error",
            username=st.session_state.get("username"),
            level="error",
            details=f"{page_name}: {e}"
        )
        st.error(
            "⚠️ Something went wrong loading this page. "
            "It's been logged — please try again or contact your admin."
        )

# ==========================================================
# LANDING / SPLASH SCREEN
# ==========================================================

if "entered" not in st.query_params:

    st.markdown(
        """
        <style>
        section[data-testid='stSidebar'] { display:none; }
        #MainMenu, header, footer { visibility:hidden; }

        html, body, [data-testid="stAppViewContainer"],
        [data-testid="stMain"], .block-container {
            overflow: hidden !important;
            padding: 0 !important;
            margin: 0 !important;
            height: 100vh !important;
        }

        [data-testid="stIFrame"] {
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            width: 100vw !important;
            height: 100vh !important;
            border: none !important;
            z-index: 9999 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    render_landing()
    st.stop()

# ==========================================================
# LOGIN / ACCOUNT SETUP
# ==========================================================

render_auth_gate()

# ==========================================================
# SIDEBAR
# ==========================================================

page = show_sidebar()

# ==========================================================
# DASHBOARD
# ==========================================================

if page == "Dashboard":

    # Get dashboard statistics from database
    try:
        stats = dashboard_stats()
    except Exception as e:
        log_activity(
            "page_error",
            username=st.session_state.get("username"),
            level="error",
            details=f"Dashboard stats: {e}"
        )
        stats = {
            "products": 0,
            "low_stock": 0,
            "categories": 0,
            "revenue_today": 0,
            "revenue_change_percent": 0,
            "revenue_change_positive": True
        }

    currency = get_setting("currency_symbol") or "₹"

    section_title(
        "Dashboard",
        "Monitor your inventory in real time."
    )

    # ----------------------------------------------------
    # Dashboard Cards
    # ----------------------------------------------------

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        stat_card(
            "Products",
            str(stats["products"]),
            f"{stats['categories']} Categories",
            True
        )

    with c2:
        stat_card(
            "Revenue Today",
            f"{currency}{stats['revenue_today']:.2f}",
            f"{'+' if stats['revenue_change_positive'] else '-'}{stats['revenue_change_percent']}% vs yesterday",
            stats["revenue_change_positive"]
        )

    with c3:
        stat_card(
            "Low Stock",
            str(stats["low_stock"]),
            "Needs attention" if stats["low_stock"] > 0 else "All good",
            stats["low_stock"] == 0
        )

    with c4:
        stat_card(
            "Categories",
            str(stats["categories"]),
            "Organized",
            True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ----------------------------------------------------
    # Chart & Jimmy AI
    # ----------------------------------------------------

    left, right = st.columns([2, 1])

    with left:

        section_title(
            "Weekly Sales",
            "Last 7 Days"
        )

        try:
            days, sales_totals = get_weekly_sales()
            weekly_sales_chart(days, sales_totals)
        except Exception as e:
            log_activity(
                "page_error",
                username=st.session_state.get("username"),
                level="error",
                details=f"Weekly sales chart: {e}"
            )
            weekly_sales_chart()

    with right:

        glass_panel(
            "Jimmy AI",
            """
            <b>Priority Recommendations</b><br><br>

            🤖 Jimmy AI is under development.<br><br>

            Once enabled, insights based on your real
            sales and stock data will appear here.
            """
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ----------------------------------------------------
    # Recent Products & Low Stock Alerts
    # ----------------------------------------------------

    left2, right2 = st.columns([2, 1])

    with left2:

        section_title(
            "Recent Products",
            "Latest inventory updates"
        )

        recent_products()

    with right2:

        try:
            low_stock_items = get_low_stock_products(limit=5)
        except Exception as e:
            log_activity(
                "page_error",
                username=st.session_state.get("username"),
                level="error",
                details=f"Low stock alerts: {e}"
            )
            low_stock_items = []

        if low_stock_items:
            alert_lines = "<br><br>".join(
                f"🔴 {item['name']} - {item['quantity']} {item['unit']} left"
                for item in low_stock_items
            )
        else:
            alert_lines = "✅ No low stock items right now."

        glass_panel(
            "Low Stock Alerts",
            alert_lines
        )

# ==========================================================
# PRODUCTS
# ==========================================================

elif page == "Products":

    safe_render(products_view.render, "Products")

# ==========================================================
# CATEGORIES
# ==========================================================

elif page == "Categories":

    safe_render(categories_view.render, "Categories")

# ==========================================================
# UNITS
# ==========================================================

elif page == "Units":

    safe_render(units_view.render, "Units")

# ==========================================================
# SALES
# ==========================================================

elif page == "Sales":

    safe_render(sales_view.render, "Sales")

# ==========================================================
# REPORTS
# ==========================================================

elif page == "Reports":

    safe_render(reports_view.render, "Reports")

# ==========================================================
# JIMMY AI
# ==========================================================

elif page == "Jimmy AI":

    section_title(
        "Jimmy AI",
        "Your AI-powered inventory assistant."
    )

    glass_panel(
        "Jimmy AI",
        """
        🤖 Jimmy AI is under development.<br><br>

        Soon it will:

        • Predict future sales<br><br>

        • Detect inventory shortages<br><br>

        • Forecast profits<br><br>

        • Recommend products to purchase<br><br>

        • Analyze customer buying patterns
        """
    )

# ==========================================================
# SETTINGS
# ==========================================================

elif page == "Settings":

    safe_render(settings_view.render, "Settings")

# ==========================================================
# MONITORING
# ==========================================================

elif page == "Monitoring":

    safe_render(monitoring_view.render, "Monitoring")