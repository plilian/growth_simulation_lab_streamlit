from __future__ import annotations

from typing import Dict, Iterable, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


CURRENCY_FIELDS = {"spend_used", "cac", "cpa", "revenue", "profit", "cpc", "cpm", "revenue_per_conversion"}
PERCENT_FIELDS = {"ctr", "conversion_rate", "margin"}
MULTIPLIER_FIELDS = {"roas"}
NUMBER_FIELDS = {"impressions", "clicks", "conversions", "risk_score", "reachable_audience"}
DAY_FIELDS = {"payback_period", "estimated_recovery_days"}


def format_metric(label: str, value: float) -> str:
    if value == float("inf"):
        return "N/A"
    if label in CURRENCY_FIELDS:
        return f"${value:,.0f}" if abs(value) >= 100 else f"${value:,.2f}"
    if label in PERCENT_FIELDS:
        return f"{value:.2%}"
    if label in MULTIPLIER_FIELDS:
        return f"{value:.2f}x"
    if label == "risk_score":
        return f"{int(round(value))}/100"
    if label in DAY_FIELDS:
        return f"{value:,.1f} days"
    if label in NUMBER_FIELDS:
        return f"{value:,.0f}"
    return f"{value:,.2f}"


def metric_card(label: str, value: str, help_text: str = "") -> str:
    return f"""
    <div class='metric-card'>
        <div class='metric-label'>{label}</div>
        <div class='metric-value'>{value}</div>
        <div class='metric-help'>{help_text}</div>
    </div>
    """


def render_metric_grid(cards: Iterable[str], columns: int = 4) -> None:
    cards = list(cards)
    for i in range(0, len(cards), columns):
        row = cards[i:i + columns]
        cols = st.columns(len(row))
        for col, card in zip(cols, row):
            with col:
                st.markdown(card, unsafe_allow_html=True)


def funnel_chart(result: Dict[str, float]) -> go.Figure:
    conversion_label = result.get("conversion_label", "Conversions")
    labels = ["Impressions", "Clicks", conversion_label, "Revenue"]
    values = [
        result["impressions"],
        result["clicks"],
        result["conversions"],
        result["revenue"],
    ]
    text = [
        f"{result['impressions']:,.0f}",
        f"{result['clicks']:,.0f}",
        f"{result['conversions']:,.1f}",
        f"${result['revenue']:,.0f}",
    ]
    fig = go.Figure(go.Funnel(y=labels, x=values, text=text, textinfo="text+percent previous", connector={"line": {"width": 1}}))
    fig.update_layout(height=420, margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e5e7eb"))
    return fig


def scenario_chart(df: pd.DataFrame) -> go.Figure:
    value_vars = [col for col in ["Conversions", "ROAS", "Profit", "Revenue"] if col in df.columns]
    melted = df.melt(id_vars="Scenario", value_vars=value_vars, var_name="Metric", value_name="Value")
    fig = px.bar(melted, x="Scenario", y="Value", color="Metric", barmode="group", height=430)
    fig.update_layout(margin=dict(l=20, r=20, t=20, b=20), legend_title_text="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e5e7eb"))
    return fig


def efficiency_chart(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    if "Conversions" in df.columns:
        fig.add_trace(go.Scatter(x=df["Budget"], y=df["Conversions"], mode="lines+markers", name="Conversions"))
    if "CAC" in df.columns:
        fig.add_trace(go.Scatter(x=df["Budget"], y=df["CAC"], mode="lines+markers", name="CAC", yaxis="y2"))
    fig.update_layout(
        height=430,
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis=dict(title="Budget"),
        yaxis=dict(title="Conversions"),
        yaxis2=dict(title="CAC", overlaying="y", side="right"),
        legend=dict(orientation="h", y=1.08, x=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e5e7eb"),
    )
    return fig


def risk_breakdown_chart(df: pd.DataFrame) -> go.Figure:
    sorted_df = df.sort_values("Score")
    fig = px.bar(sorted_df, x="Score", y="Risk Driver", orientation="h", height=320)
    fig.update_layout(margin=dict(l=20, r=20, t=20, b=20), showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e5e7eb"))
    return fig


def style_dataframe(df: pd.DataFrame | List[dict], currency_cols: List[str], ratio_cols: List[str], float_cols: List[str]) -> pd.io.formats.style.Styler:
    if isinstance(df, list):
        df = pd.DataFrame(df)
    formatters = {col: "${:,.0f}" for col in currency_cols if col in df.columns}
    formatters.update({col: "{:.2f}x" for col in ratio_cols if col in df.columns})
    formatters.update({col: "{:,.1f}" for col in float_cols if col in df.columns})
    return df.style.format(formatters)
