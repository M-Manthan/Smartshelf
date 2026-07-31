import streamlit as st

from components.ui import section_title, empty_state


def render():

    section_title(
        "Reports",
        "Business reports and analytics."
    )

    empty_state(
        "📊",
        "Reports are coming soon",
        "Once sales tracking is live, you'll get profit summaries, "
        "top-selling products, and inventory trend reports here."
    )
