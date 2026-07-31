import streamlit as st
from textwrap import dedent

def section_title(title, subtitle=""):
    st.markdown(
        dedent(f"""
        <div class="section-header">
            <div>
                <div class="section-title">{title}</div>
                <div class="section-subtitle">{subtitle}</div>
            </div>
        </div>
        """),
        unsafe_allow_html=True
    )

def badge(text, kind="gray"):
    """kind: green | red | amber | gray"""
    st.markdown(
        f'<span class="badge badge-{kind}">{text}</span>',
        unsafe_allow_html=True
    )


def empty_state(icon, title, subtitle=""):
    st.markdown(
        dedent(f"""
        <div class="empty-state">
            <div class="icon">{icon}</div>
            <div class="title">{title}</div>
            <div>{subtitle}</div>
        </div>
        """),
        unsafe_allow_html=True
    )


def glass_panel(title, body):
    body = dedent(body).strip()  # <-- normalize the body's own indentation first

    st.markdown(
        dedent(f"""
        <div class="glass-panel">
            <div class="glass-title">{title}</div>
            <div class="glass-body">{body}</div>
        </div>
        """),
        unsafe_allow_html=True
    )