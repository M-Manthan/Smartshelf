import streamlit as st
import pandas as pd

from components.ui import section_title, empty_state
from database.product_repository import get_all_products
from database.sales_repository import record_sale, get_recent_sales, get_today_summary
from database.settings_repository import get_setting
from database.activity_repository import log_activity


def render():

    section_title(
        "Sales",
        "Record sales and track transactions."
    )

    products = get_all_products(active_only=True)

    if not products:
        empty_state(
            "📦",
            "No products to sell yet",
            "Add products from the Products page before recording a sale."
        )
        return

    currency = get_setting("currency_symbol") or "₹"

    _render_summary(currency)

    st.markdown("<br>", unsafe_allow_html=True)

    with st.expander("🧾 Record a Sale", expanded=False):
        _render_sale_form(products, currency)

    st.markdown("<br>", unsafe_allow_html=True)

    _render_recent_sales(currency)


def _render_summary(currency):

    summary = get_today_summary()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Today's Revenue", f"{currency}{summary['revenue']:.2f}")

    with col2:
        st.metric("Units Sold Today", summary["units_sold"])

    with col3:
        st.metric("Transactions Today", summary["transactions"])


def _render_sale_form(products, currency):

    product_names = [p["name"] for p in products]

    with st.form("record_sale_form", clear_on_submit=True):

        selected_name = st.selectbox("Product", options=product_names)

        selected_product = next(p for p in products if p["name"] == selected_name)

        st.caption(
            f"Available stock: {selected_product['quantity']} {selected_product['unit']} · "
            f"Suggested price: {currency}{selected_product['selling_price']}"
        )

        col1, col2 = st.columns(2)

        with col1:
            quantity = st.number_input(
                "Quantity Sold",
                min_value=1,
                step=1,
                value=1
            )

        with col2:
            unit_price = st.number_input(
                f"Unit Price ({currency})",
                min_value=0.0,
                step=0.5,
                value=float(selected_product["selling_price"])
            )

        submitted = st.form_submit_button("Record Sale")

        if submitted:
            success, error = record_sale(
                selected_product["id"],
                int(quantity),
                unit_price
            )

            if success:
                log_activity(
                    "sale_recorded",
                    username=st.session_state.get("username"),
                    level="info",
                    details=f"{int(quantity)} x {selected_name} for {currency}{quantity * unit_price:.2f}"
                )
                st.success(
                    f"✅ Recorded sale of {int(quantity)} x {selected_name} "
                    f"for {currency}{quantity * unit_price:.2f}"
                )
                st.rerun()
            else:
                log_activity(
                    "sale_failed",
                    username=st.session_state.get("username"),
                    level="warning",
                    details=error
                )
                st.error(f"❌ {error}")


def _render_recent_sales(currency):

    st.markdown("**Recent Transactions**")

    sales = get_recent_sales(limit=15)

    if not sales:
        empty_state(
            "🧾",
            "No sales recorded yet",
            "Sales you record will show up here."
        )
        return

    df = pd.DataFrame({
        "Product": [s["product_name"] for s in sales],
        "Quantity": [s["quantity"] for s in sales],
        "Unit Price": [f"{currency}{s['unit_price']:.2f}" for s in sales],
        "Total": [f"{currency}{s['total_amount']:.2f}" for s in sales],
        "Date": [s["sale_date"] for s in sales]
    })

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )
