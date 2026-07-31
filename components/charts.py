import plotly.graph_objects as go
import streamlit as st


def weekly_sales_chart(days=None, sales=None):

    if days is None or sales is None:
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        sales = [0, 0, 0, 0, 0, 0, 0]

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=days,
            y=sales,
            mode="lines+markers",
            line=dict(
                color="#60A5FA",
                width=4,
                shape="spline"
            ),
            marker=dict(
                size=10,
                color="#8B5CF6"
            ),
            fill="tozeroy",
            fillcolor="rgba(96,165,250,0.15)"
        )
    )

    fig.update_layout(

        height=350,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20
        ),

        font=dict(
            color="white",
            family="Poppins"
        ),

        xaxis=dict(
            showgrid=False,
            zeroline=False
        ),

        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(255,255,255,.08)",
            zeroline=False
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )