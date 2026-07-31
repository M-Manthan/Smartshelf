import streamlit as st
from textwrap import dedent

def stat_card(title, value, change, positive=True):

    color = "#22C55E" if positive else "#EF4444"
    arrow = "▲" if positive else "▼"

    st.markdown(
        dedent(f"""
        <div class="card">
            <div class="card-title">{title}</div>
            <div class="card-value">{value}</div>
            <div class="card-change" style="color:{color};">{arrow} {change}</div>
        </div>
        """),
        unsafe_allow_html=True
    )