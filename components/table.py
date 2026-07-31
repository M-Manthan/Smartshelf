import streamlit as st
import pandas as pd

from database.product_repository import get_all_products


def recent_products(limit=5):

    products = get_all_products(active_only=True)

    # Most recently added/updated first
    products = sorted(products, key=lambda p: p["id"], reverse=True)[:limit]

    if not products:
        st.caption("No products yet. Add your first product from the Products page.")
        return

    df = pd.DataFrame({
        "Product": [p["name"] for p in products],
        "Stock": [p["quantity"] for p in products],
        "Category": [p["category"] for p in products]
    })

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )
