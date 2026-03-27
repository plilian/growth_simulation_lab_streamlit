from __future__ import annotations

import streamlit as st

from simulator import (
    CampaignInputs,
    build_budget_efficiency_curve,
    build_risk_breakdown,
    build_scenarios,
    formulas_reference,
    generate_recommendations,
    get_model_assumptions,
    simulate_campaign,
)
from styles import CUSTOM_CSS
from ui_components import (
    efficiency_chart,
    format_metric,
    funnel_chart,
    metric_card,
    render_metric_grid,
    risk_breakdown_chart,
    scenario_chart,
    style_dataframe,
)


st.set_page_config(page_title="Growth Simulation Lab", page_icon="📈", layout="wide", initial_sidebar_state="expanded")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


CATEGORY_OBJECTIVES = {
    "Ecommerce": ["Traffic", "Conversions"],
    "SaaS / B2B": ["Traffic", "Lead generation", "Conversions"],
    "Lead Gen": ["Traffic", "Lead generation"],
    "Mobile App": ["Traffic", "App installs"],
    "Education": ["Traffic", "Lead generation", "Conversions"],
    "Marketplace": ["Traffic", "Conversions"],
    "Local Services": ["Traffic", "Lead generation"],
    "Media / Content": ["Traffic", "Conversions"],
}


def _hero() -> None:
    st.markdown(
        """
        <div class='hero-card'>
            <div class='pill'>Active Module: Marketing Campaign Simulator</div>
            <div class='hero-title'>Growth Simulation Lab</div>
            <div class='hero-subtitle'>Model campaign outcomes using public benchmarks</div>
            <div class='hero-desc'>
                A deterministic campaign planning tool that estimates media performance using real public benchmark data,
                category patterns, and market conditions — without forcing users to manually input media math.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_inputs() -> CampaignInputs:
    with st.sidebar:
        st.markdown("## Simulation Inputs")
        st.caption("Give the business context. The model estimates the media mechanics.")

        campaign_name = st.text_input("Campaign name", "Q2 Growth Push")

        st.markdown("### Business Context")
        category = st.selectbox("Business category", list(CATEGORY_OBJECTIVES.keys()), index=0)
        objective = st.selectbox("Objective", CATEGORY_OBJECTIVES[category], index=0)
        primary_channel = st.selectbox(
            "Primary channel",
            ["Meta Ads", "Google Search", "Google Display", "TikTok Ads", "LinkedIn Ads"],
            index=0,
        )

        st.markdown("### Campaign Setup")
        budget = st.number_input("Total budget", min_value=1000.0, value=10000.0, step=500.0)
        duration_days = st.slider("Duration (days)", 7, 120, 30)
        audience_size = st.number_input("Audience size", min_value=10000, value=800000, step=10000)
        conversion_value = st.number_input("Average value per conversion", min_value=1.0, value=95.0, step=5.0)

        st.markdown("### Campaign Conditions")
        audience_temperature = st.select_slider("Audience temperature", options=["Cold", "Warm", "Hot"], value="Warm")
        funnel_quality = st.select_slider("Funnel quality", options=["Weak", "Average", "Strong"], value="Average")
        creative_quality = st.select_slider("Creative quality", options=["Weak", "Average", "Strong"], value="Average")
        saturation_level = st.select_slider("Saturation level", options=["Low", "Medium", "High"], value="Medium")

        st.markdown("### Targets")
        target_cac = st.number_input("Target CAC", min_value=1.0, value=55.0, step=1.0)
        target_roas = st.number_input("Target ROAS", min_value=0.2, value=1.8, step=0.1)

        st.markdown("### Scenario Controls")
        best_case_uplift = st.slider("Best case uplift %", 0.0, 0.50, 0.18, 0.01)
        worst_case_decline = st.slider("Worst case decline %", 0.0, 0.50, 0.15, 0.01)

        st.markdown("### Display")
        show_formulas = st.toggle("Show formulas", value=False)
        show_detailed_explanation = st.toggle("Show detailed explanation", value=True)

    return CampaignInputs(
        campaign_name=campaign_name,
        category=category,
        objective=objective,
        primary_channel=primary_channel,
        budget=budget,
        duration_days=duration_days,
        audience_size=int(audience_size),
        conversion_value=conversion_value,
        target_cac=target_cac,
        target_roas=target_roas,
        audience_temperature=audience_temperature,
        funnel_quality=funnel_quality,
        creative_quality=creative_quality,
        saturation_level=saturation_level,
        best_case_uplift=best_case_uplift,
        worst_case_decline=worst_case_decline,
        show_formulas=show_formulas,
        show_detailed_explanation=show_detailed_explanation,
    )


_hero()
inputs = build_inputs()
result = simulate_campaign(inputs)
scenario_df = build_scenarios(inputs)
efficiency_df = build_budget_efficiency_curve(inputs)
risk_df = build_risk_breakdown(result, inputs)
verdict, summary, recs = generate_recommendations(result, inputs)
assumptions = get_model_assumptions(inputs)

conversion_label = result.get("conversion_label", "Conversions")
pricing_model = result.get("pricing_model", "cpm").upper()

st.markdown("### Contact me!")
st.markdown(
    """
    <div class='cta-card'>
        <div class='section-title'>Dev: Parham Lilian</div>
        <div class='section-subtitle'>Contact me!</div>
        <div class='small-note'>
            Website: parhamlilian.com &nbsp; • &nbsp;
            LinkedIn: linkedin.com/in/parhamlilian &nbsp; • &nbsp;
            Email: parhamlilian@gmail.com
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("### Campaign Overview")
overview_cols = st.columns([1.6, 1, 1, 1])
overview_subtitle = f"{inputs.category} • {inputs.objective} • {inputs.primary_channel} • {inputs.duration_days} days"

overview_cols[0].markdown(
    f"""
    <div class='section-card'>
        <div class='section-title'>{inputs.campaign_name}</div>
        <div class='section-subtitle'>{overview_subtitle}</div>
    </div>
    """,
    unsafe_allow_html=True,
)
overview_cols[1].metric("Budget", f"${inputs.budget:,.0f}")
overview_cols[2].metric("Audience", f"{inputs.audience_size:,.0f}")
overview_cols[3].metric("Target ROAS", f"{inputs.target_roas:.2f}x")

st.markdown("### Model Assumptions")
benchmark_cost = assumptions["cpm"] if pricing_model == "CPM" else assumptions["cpc"]
benchmark_cost_label = f"Estimated {pricing_model}"
benchmark_cost_value = f"${benchmark_cost:.2f}"
st.markdown(
    f"""
    <div class='section-card'>
        <div class='section-title'>Estimated using public benchmark data</div>
        <div class='section-subtitle'>
            Based on <strong>{inputs.category}</strong>, <strong>{inputs.primary_channel}</strong>, <strong>{inputs.objective}</strong>,
            then adjusted for audience temperature, funnel quality, creative quality, and saturation.
        </div>
        <div class='small-note'>
            {benchmark_cost_label}: <strong>{benchmark_cost_value}</strong>
            &nbsp; • &nbsp;
            Estimated CTR: <strong>{assumptions['ctr']:.2%}</strong>
            &nbsp; • &nbsp;
            Estimated CVR: <strong>{assumptions['cvr']:.2%}</strong>
            &nbsp; • &nbsp;
            Frequency benchmark: <strong>{assumptions['freq_cap']:.1f}</strong>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("### Core KPI Snapshot")
metric_specs = [
    ("Estimated Impressions", "impressions", "Projected top-of-funnel delivery"),
    ("Estimated Clicks", "clicks", "Projected traffic volume"),
    (f"Estimated {conversion_label}", "conversions", f"Primary outcome volume ({conversion_label.lower()})"),
    ("Spend Used", "spend_used", "Modeled media spend deployed"),
    ("CAC / CPA", "cac", f"Cost per {conversion_label[:-1].lower() if conversion_label.endswith('s') else conversion_label.lower()}"),
    ("ROAS", "roas", "Revenue efficiency"),
    ("Estimated Revenue", "revenue", "Modeled gross value created"),
    ("Profit / Loss", "profit", "Revenue minus spend"),
    ("Estimated Recovery Days", "estimated_recovery_days", "Modeled time to recover spend"),
    ("Risk Score", "risk_score", "0 = low risk, 100 = high risk"),
    ("Effective CTR", "ctr", "Adjusted click-through rate"),
    ("Effective CVR", "conversion_rate", "Adjusted conversion rate"),
]
render_metric_grid([metric_card(label, format_metric(key, result[key]), desc) for label, key, desc in metric_specs], columns=4)

left, right = st.columns([1.1, 1])
with left:
    st.markdown("### Funnel Visualization")
    st.plotly_chart(funnel_chart(result), use_container_width=True)
with right:
    st.markdown("### Risk & Recommendation")
    st.markdown(
        f"""
        <div class='insight-box'>
            <h4>{verdict}</h4>
            <p>{summary}</p>
            <ul>{''.join(f'<li>{rec}</li>' for rec in recs)}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.plotly_chart(risk_breakdown_chart(risk_df), use_container_width=True)

st.markdown("### Scenario Comparison")
scenario_cols = st.columns([1.15, 0.85])
with scenario_cols[0]:
    st.plotly_chart(scenario_chart(scenario_df), use_container_width=True)
with scenario_cols[1]:
    st.dataframe(
        style_dataframe(
            scenario_df,
            currency_cols=["CAC", "Revenue", "Profit"],
            ratio_cols=["ROAS"],
            float_cols=["Conversions", "Estimated Recovery Days", "Risk Score"],
        ),
        use_container_width=True,
        hide_index=True,
    )

st.markdown("### Budget Efficiency & Diminishing Returns")
st.caption("Use the curve below to identify the budget range where additional spend starts producing weaker incremental efficiency.")
st.plotly_chart(efficiency_chart(efficiency_df), use_container_width=True)

if inputs.show_detailed_explanation:
    explain_cols = st.columns(4)
    explain_cols[0].metric("Effective CTR", f"{result['ctr']:.2%}")
    explain_cols[1].metric("Effective CVR", f"{result['conversion_rate']:.2%}")
    explain_cols[2].metric("Average Frequency", f"{result['raw_frequency']:.2f}")
    explain_cols[3].metric("Pressure Index", f"{result['adjustments']['pressure_index']:.2f}")
    st.markdown(
        f"""
        <div class='section-card'>
            <div class='section-title'>How the model adjusts performance</div>
            <div class='section-subtitle'>
                The simulator starts from public benchmark data, applies category patterns, then adjusts media efficiency using
                audience temperature, funnel quality, creative quality, and saturation pressure.
            </div>
            <div class='small-note'>
                Diminishing penalty: <strong>{result['adjustments']['diminishing_penalty']:.2f}</strong>
                &nbsp; • &nbsp;
                CTR penalty: <strong>{result['adjustments']['ctr_penalty']:.2f}</strong>
                &nbsp; • &nbsp;
                CVR penalty: <strong>{result['adjustments']['cvr_penalty']:.2f}</strong>
                &nbsp; • &nbsp;
                Fatigue multiplier: <strong>{result['adjustments']['fatigue_penalty']:.2f}</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

if inputs.show_formulas:
    st.markdown("### Formula Reference")
    for formula in formulas_reference(result):
        st.code(formula, language="text")

st.markdown("### Product Roadmap")
st.markdown(
    """
    <div class='coming-soon-grid'>
        <div class='coming-soon-card'>
            <h4>Pricing Strategy Simulator</h4>
            <p>Coming Soon — test pricing elasticity, break-even thresholds, and monetization scenarios.</p>
        </div>
        <div class='coming-soon-card'>
            <h4>Funnel Optimization Lab</h4>
            <p>Coming Soon — model step-by-step funnel improvements and prioritize bottlenecks.</p>
        </div>
        <div class='coming-soon-card'>
            <h4>LTV Forecasting Studio</h4>
            <p>Coming Soon — estimate long-term customer value with deterministic retention curves.</p>
        </div>
        <div class='coming-soon-card'>
            <h4>Channel Mix Planner</h4>
            <p>Coming Soon — compare spend allocation strategies across channels.</p>
        </div>
        <div class='coming-soon-card'>
            <h4>Retention Scenario Builder</h4>
            <p>Coming Soon — pressure-test repeat purchase assumptions and value durability.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("### Customization & Contact")
st.markdown(
    """
    <div class='cta-card'>
        <div class='section-title'>Want a tailored version for your business?</div>
        <div class='section-subtitle'>Contact me!</div>
        <div class='small-note'>
            Website: parhamlilian.com &nbsp; • &nbsp;
            LinkedIn: linkedin.com/in/parhamlilian &nbsp; • &nbsp;
            Email: parhamlilian@gmail.com
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
