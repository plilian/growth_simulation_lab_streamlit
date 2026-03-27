from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd


# Channel baselines seeded from recent public benchmark sources.
# Pricing model:
# - "cpc": intent-led channels where CPC is a more believable control surface.
# - "cpm": impression-led channels where CPM is the better baseline.
CHANNEL_BASELINES = {
    "Meta Ads": {
        "Traffic": {"pricing_model": "cpc", "cpc": 0.70, "ctr": 0.0171, "cvr": 0.020, "freq_cap": 2.8},
        "Lead generation": {"pricing_model": "cpc", "cpc": 1.92, "ctr": 0.0259, "cvr": 0.0772, "freq_cap": 2.6},
        "Conversions": {"pricing_model": "cpm", "cpm": 7.47, "ctr": 0.0110, "cvr": 0.0280, "freq_cap": 3.0},
        "App installs": {"pricing_model": "cpm", "cpm": 7.47, "ctr": 0.0125, "cvr": 0.0220, "freq_cap": 3.2},
    },
    "Google Search": {
        "Traffic": {"pricing_model": "cpc", "cpc": 5.26, "ctr": 0.0666, "cvr": 0.0300, "freq_cap": 1.8},
        "Lead generation": {"pricing_model": "cpc", "cpc": 5.26, "ctr": 0.0666, "cvr": 0.0752, "freq_cap": 1.7},
        "Conversions": {"pricing_model": "cpc", "cpc": 5.26, "ctr": 0.0666, "cvr": 0.0752, "freq_cap": 1.7},
        "App installs": {"pricing_model": "cpc", "cpc": 5.26, "ctr": 0.0450, "cvr": 0.0350, "freq_cap": 1.8},
    },
    "Google Display": {
        "Traffic": {"pricing_model": "cpc", "cpc": 0.63, "ctr": 0.0046, "cvr": 0.0040, "freq_cap": 3.4},
        "Lead generation": {"pricing_model": "cpc", "cpc": 0.63, "ctr": 0.0046, "cvr": 0.0077, "freq_cap": 3.1},
        "Conversions": {"pricing_model": "cpc", "cpc": 0.63, "ctr": 0.0046, "cvr": 0.0077, "freq_cap": 3.1},
        "App installs": {"pricing_model": "cpc", "cpc": 0.63, "ctr": 0.0046, "cvr": 0.0065, "freq_cap": 3.3},
    },
    "TikTok Ads": {
        "Traffic": {"pricing_model": "cpm", "cpm": 9.16, "ctr": 0.0084, "cvr": 0.0040, "freq_cap": 3.4},
        "Lead generation": {"pricing_model": "cpm", "cpm": 9.16, "ctr": 0.0072, "cvr": 0.0100, "freq_cap": 3.1},
        "Conversions": {"pricing_model": "cpm", "cpm": 9.16, "ctr": 0.0084, "cvr": 0.0046, "freq_cap": 3.2},
        "App installs": {"pricing_model": "cpm", "cpm": 9.16, "ctr": 0.0095, "cvr": 0.0120, "freq_cap": 3.5},
    },
    "LinkedIn Ads": {
        "Traffic": {"pricing_model": "cpc", "cpc": 3.30, "ctr": 0.0058, "cvr": 0.0100, "freq_cap": 2.2},
        "Lead generation": {"pricing_model": "cpc", "cpc": 3.30, "ctr": 0.0058, "cvr": 0.0170, "freq_cap": 2.3},
        "Conversions": {"pricing_model": "cpc", "cpc": 3.30, "ctr": 0.0050, "cvr": 0.0150, "freq_cap": 2.1},
        "App installs": {"pricing_model": "cpc", "cpc": 3.30, "ctr": 0.0045, "cvr": 0.0100, "freq_cap": 2.1},
    },
}

# Category multipliers anchor the broad business vertical to the public benchmark data.
# Ratios are based on public Google/Meta benchmark patterns, then reused across channels.
CATEGORY_FACTORS = {
    "Ecommerce": {"ctr": 1.00, "cvr": 0.90, "cost": 0.95, "value": 1.00},
    "SaaS / B2B": {"ctr": 0.90, "cvr": 0.95, "cost": 1.20, "value": 1.25},
    "Lead Gen": {"ctr": 1.00, "cvr": 1.15, "cost": 1.05, "value": 1.00},
    "Mobile App": {"ctr": 1.10, "cvr": 0.95, "cost": 0.95, "value": 0.90},
    "Education": {"ctr": 1.08, "cvr": 1.05, "cost": 0.95, "value": 0.95},
    "Marketplace": {"ctr": 1.00, "cvr": 0.95, "cost": 1.00, "value": 1.05},
    "Local Services": {"ctr": 0.95, "cvr": 1.20, "cost": 1.10, "value": 1.10},
    "Media / Content": {"ctr": 1.15, "cvr": 0.60, "cost": 0.85, "value": 0.70},
}

AUDIENCE_TEMPERATURE_FACTORS = {
    "Cold": {"ctr": 0.90, "cvr": 0.75, "reach": 1.05},
    "Warm": {"ctr": 1.00, "cvr": 1.00, "reach": 1.00},
    "Hot": {"ctr": 1.12, "cvr": 1.22, "reach": 0.88},
}

FUNNEL_QUALITY_FACTORS = {
    "Weak": {"cvr": 0.80},
    "Average": {"cvr": 1.00},
    "Strong": {"cvr": 1.20},
}

CREATIVE_QUALITY_FACTORS = {
    "Weak": {"ctr": 0.84},
    "Average": {"ctr": 1.00},
    "Strong": {"ctr": 1.18},
}

SATURATION_FACTORS = {
    "Low": {"reach": 1.10, "cost": 0.95, "fatigue": 0.90},
    "Medium": {"reach": 1.00, "cost": 1.00, "fatigue": 1.00},
    "High": {"reach": 0.82, "cost": 1.12, "fatigue": 1.18},
}

OBJECTIVE_LABELS = {
    "Traffic": "Visits",
    "Conversions": "Conversions",
    "App installs": "Installs",
    "Lead generation": "Leads",
}

OBJECTIVE_VALUE_FACTORS = {
    "Traffic": 0.60,
    "Conversions": 1.00,
    "App installs": 0.85,
    "Lead generation": 0.95,
}

OBJECTIVE_CVR_FLOORS = {
    "Traffic": 0.008,
    "Conversions": 0.020,
    "App installs": 0.015,
    "Lead generation": 0.030,
}


@dataclass
class CampaignInputs:
    campaign_name: str
    category: str
    objective: str
    primary_channel: str
    budget: float
    duration_days: int
    audience_size: int
    conversion_value: float
    target_cac: float
    target_roas: float
    audience_temperature: str
    funnel_quality: str
    creative_quality: str
    saturation_level: str
    best_case_uplift: float
    worst_case_decline: float
    show_formulas: bool
    show_detailed_explanation: bool


def _safe_divide(a: float, b: float) -> float:
    return a / b if b not in (0, 0.0) else 0.0


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def get_model_assumptions(inputs: CampaignInputs) -> Dict[str, float]:
    base = CHANNEL_BASELINES[inputs.primary_channel][inputs.objective]
    category_adj = CATEGORY_FACTORS[inputs.category]
    audience_adj = AUDIENCE_TEMPERATURE_FACTORS[inputs.audience_temperature]
    funnel_adj = FUNNEL_QUALITY_FACTORS[inputs.funnel_quality]
    creative_adj = CREATIVE_QUALITY_FACTORS[inputs.creative_quality]
    saturation_adj = SATURATION_FACTORS[inputs.saturation_level]

    ctr = base["ctr"] * category_adj["ctr"] * audience_adj["ctr"] * creative_adj["ctr"]
    cvr = base["cvr"] * category_adj["cvr"] * audience_adj["cvr"] * funnel_adj["cvr"]
    freq_cap = base["freq_cap"]
    reachable_ratio = _clamp(0.62 * audience_adj["reach"] * saturation_adj["reach"], 0.20, 0.92)

    assumptions: Dict[str, float] = {
        "pricing_model": 1.0 if base["pricing_model"] == "cpm" else 0.0,
        "ctr": ctr,
        "cvr": cvr,
        "freq_cap": freq_cap,
        "reachable_ratio": reachable_ratio,
        "base_ctr": base["ctr"],
        "base_cvr": base["cvr"],
        "cost_factor": category_adj["cost"] * saturation_adj["cost"],
        "value_factor": OBJECTIVE_VALUE_FACTORS[inputs.objective] * category_adj["value"],
        "fatigue_factor": saturation_adj["fatigue"],
    }

    if base["pricing_model"] == "cpm":
        assumptions["cpm"] = base["cpm"] * category_adj["cost"] * saturation_adj["cost"]
        assumptions["base_cpm"] = base["cpm"]
        assumptions["cpc"] = _safe_divide(assumptions["cpm"], ctr * 1000)
    else:
        assumptions["cpc"] = base["cpc"] * category_adj["cost"] * saturation_adj["cost"]
        assumptions["base_cpc"] = base["cpc"]
        assumptions["cpm"] = assumptions["cpc"] * ctr * 1000

    return assumptions


def _simulate_from_assumptions(inputs: CampaignInputs, assumptions: Dict[str, float]) -> Dict[str, Any]:
    pricing_model = "cpm" if assumptions.get("pricing_model", 0.0) == 1.0 else "cpc"
    base_ctr = assumptions["ctr"]
    base_cvr = assumptions["cvr"]
    freq_cap = assumptions["freq_cap"]
    reachable_audience = max(inputs.audience_size * assumptions["reachable_ratio"], 1.0)

    if pricing_model == "cpm":
        base_cpm = max(assumptions["cpm"], 0.01)
        impressions_pre = _safe_divide(inputs.budget, base_cpm) * 1000
    else:
        base_cpc = max(assumptions["cpc"], 0.01)
        clicks_pre = _safe_divide(inputs.budget, base_cpc)
        impressions_pre = _safe_divide(clicks_pre, max(base_ctr, 1e-6))

    raw_frequency_pre = _safe_divide(impressions_pre, reachable_audience)
    frequency_pressure = _safe_divide(raw_frequency_pre, max(freq_cap, 0.1))
    excess_pressure = max(0.0, frequency_pressure - 1.0)
    fatigue = assumptions["fatigue_factor"]

    ctr_penalty = max(0.55, 1 - excess_pressure * 0.18 * fatigue)
    cvr_penalty = max(0.50, 1 - excess_pressure * 0.16 * fatigue)
    cost_penalty = min(1.60, 1 + excess_pressure * 0.10 * fatigue)
    fatigue_penalty = min(1.45, 1 + excess_pressure * 0.12 * fatigue)

    effective_ctr = base_ctr * ctr_penalty
    effective_cvr = max(base_cvr * cvr_penalty / fatigue_penalty, 0.00001)

    if pricing_model == "cpm":
        effective_cpm = assumptions["cpm"] * cost_penalty
        impressions = _safe_divide(inputs.budget, effective_cpm) * 1000
        clicks = impressions * effective_ctr
        spend_used = inputs.budget
        effective_cpc = _safe_divide(spend_used, clicks)
    else:
        effective_cpc = assumptions["cpc"] * cost_penalty
        clicks = _safe_divide(inputs.budget, effective_cpc)
        impressions = _safe_divide(clicks, max(effective_ctr, 1e-6))
        spend_used = inputs.budget
        effective_cpm = _safe_divide(spend_used, impressions) * 1000 if impressions > 0 else 0.0

    conversions = clicks * effective_cvr
    realized_value_per_conversion = inputs.conversion_value * assumptions["value_factor"]
    revenue = conversions * realized_value_per_conversion
    cac = _safe_divide(spend_used, conversions)
    roas = _safe_divide(revenue, spend_used)
    profit = revenue - spend_used
    margin = _safe_divide(profit, revenue) if revenue > 0 else -1.0
    spend_per_day = _safe_divide(spend_used, inputs.duration_days)
    revenue_per_day = _safe_divide(revenue, inputs.duration_days)
    estimated_recovery_days = _safe_divide(spend_used, revenue_per_day) if revenue_per_day > 0 else float("inf")

    risk_score = compute_risk_score(
        cac=cac,
        target_cac=inputs.target_cac,
        roas=roas,
        target_roas=inputs.target_roas,
        frequency_pressure=frequency_pressure,
        effective_cvr=effective_cvr,
        profit=profit,
        margin=margin,
        pressure_index=excess_pressure,
        objective=inputs.objective,
    )

    adjustments = {
        "pressure_index": excess_pressure,
        "diminishing_penalty": 1 / (1 + excess_pressure),
        "ctr_penalty": ctr_penalty,
        "cvr_penalty": cvr_penalty,
        "cpm_penalty": cost_penalty,
        "fatigue_penalty": fatigue_penalty,
    }

    return {
        "campaign_name": inputs.campaign_name,
        "category": inputs.category,
        "objective": inputs.objective,
        "primary_channel": inputs.primary_channel,
        "conversion_label": OBJECTIVE_LABELS.get(inputs.objective, "Conversions"),
        "impressions": impressions,
        "clicks": clicks,
        "conversions": conversions,
        "spend_used": spend_used,
        "cpm": effective_cpm,
        "ctr": effective_ctr,
        "cpc": effective_cpc,
        "conversion_rate": effective_cvr,
        "cac": cac,
        "cpa": cac,
        "revenue": revenue,
        "roas": roas,
        "profit": profit,
        "margin": margin,
        "payback_period": estimated_recovery_days,
        "estimated_recovery_days": estimated_recovery_days,
        "risk_score": risk_score,
        "spend_per_day": spend_per_day,
        "revenue_per_day": revenue_per_day,
        "raw_frequency": _safe_divide(impressions, reachable_audience),
        "frequency_pressure": frequency_pressure,
        "reachable_audience": reachable_audience,
        "adjustments": adjustments,
        "revenue_per_conversion": realized_value_per_conversion,
        "model_assumptions": assumptions,
        "pricing_model": pricing_model,
    }


def simulate_campaign(inputs: CampaignInputs) -> Dict[str, Any]:
    assumptions = get_model_assumptions(inputs)
    return _simulate_from_assumptions(inputs, assumptions)


def compute_risk_score(
    cac: float,
    target_cac: float,
    roas: float,
    target_roas: float,
    frequency_pressure: float,
    effective_cvr: float,
    profit: float,
    margin: float,
    pressure_index: float,
    objective: str,
) -> int:
    risk = 0.0
    cvr_floor = OBJECTIVE_CVR_FLOORS.get(objective, 0.02)

    cac_ratio = _safe_divide(cac, max(target_cac, 1e-9))
    roas_ratio = _safe_divide(roas, max(target_roas, 1e-9))

    risk += min(28, max(0.0, (cac_ratio - 1.0) * 30))
    risk += min(24, max(0.0, (1.0 - roas_ratio) * 32))
    risk += min(16, max(0.0, (frequency_pressure - 1.0) * 14))
    risk += min(10, max(0.0, (cvr_floor - effective_cvr) * 260))
    risk += 12 if profit < 0 else 0
    risk += min(8, max(0.0, (0.12 - margin) * 24))
    risk += min(10, max(0.0, pressure_index * 9))

    return int(np.clip(round(risk), 0, 100))


def _apply_scenario(assumptions: Dict[str, float], direction: str, magnitude: float) -> Dict[str, float]:
    updated = assumptions.copy()
    if direction == "best":
        updated["ctr"] *= 1 + magnitude * 0.70
        updated["cvr"] *= 1 + magnitude * 0.65
        if updated.get("pricing_model", 0.0) == 1.0:
            updated["cpm"] *= 1 - magnitude * 0.30
            updated["cpc"] = _safe_divide(updated["cpm"], updated["ctr"] * 1000)
        else:
            updated["cpc"] *= 1 - magnitude * 0.30
            updated["cpm"] = updated["cpc"] * updated["ctr"] * 1000
    else:
        updated["ctr"] *= 1 - magnitude * 0.70
        updated["cvr"] *= 1 - magnitude * 0.65
        if updated.get("pricing_model", 0.0) == 1.0:
            updated["cpm"] *= 1 + magnitude * 0.30
            updated["cpc"] = _safe_divide(updated["cpm"], updated["ctr"] * 1000)
        else:
            updated["cpc"] *= 1 + magnitude * 0.30
            updated["cpm"] = updated["cpc"] * updated["ctr"] * 1000
    return updated


def build_scenarios(inputs: CampaignInputs) -> pd.DataFrame:
    base_assumptions = get_model_assumptions(inputs)
    rows: List[Dict[str, Any]] = []

    for scenario_name, magnitude, direction in [
        ("Best Case", inputs.best_case_uplift, "best"),
        ("Base Case", 0.0, "base"),
        ("Worst Case", inputs.worst_case_decline, "worst"),
    ]:
        assumptions = base_assumptions if direction == "base" else _apply_scenario(base_assumptions, direction, magnitude)
        simulated = _simulate_from_assumptions(inputs, assumptions)
        rows.append(
            {
                "Scenario": scenario_name,
                "Conversions": simulated["conversions"],
                "CAC": simulated["cac"],
                "ROAS": simulated["roas"],
                "Revenue": simulated["revenue"],
                "Profit": simulated["profit"],
                "Estimated Recovery Days": simulated["estimated_recovery_days"],
                "Risk Score": simulated["risk_score"],
            }
        )
    return pd.DataFrame(rows)


def build_budget_efficiency_curve(inputs: CampaignInputs, points: int = 12) -> pd.DataFrame:
    budget_values = np.linspace(max(1000, inputs.budget * 0.35), max(2500, inputs.budget * 1.8), points)
    rows: List[Dict[str, Any]] = []
    for budget in budget_values:
        scenario_inputs = replace(inputs, budget=float(budget))
        result = simulate_campaign(scenario_inputs)
        rows.append(
            {
                "Budget": budget,
                "Conversions": result["conversions"],
                "CAC": result["cac"],
                "ROAS": result["roas"],
                "Revenue": result["revenue"],
                "Profit": result["profit"],
                "Risk Score": result["risk_score"],
            }
        )
    return pd.DataFrame(rows)


def build_risk_breakdown(result: Dict[str, Any], inputs: CampaignInputs) -> pd.DataFrame:
    cvr_floor = OBJECTIVE_CVR_FLOORS.get(inputs.objective, 0.02)
    components = [
        ("CAC pressure", min(28, max(0, (_safe_divide(result["cac"], max(inputs.target_cac, 1e-9)) - 1) * 30))),
        ("ROAS shortfall", min(24, max(0, (1 - _safe_divide(result["roas"], max(inputs.target_roas, 1e-9))) * 32))),
        ("Frequency pressure", min(16, max(0, (result["frequency_pressure"] - 1) * 14))),
        ("Weak CVR", min(10, max(0, (cvr_floor - result["conversion_rate"]) * 260))),
        ("Profitability", 12 if result["profit"] < 0 else 1),
        ("Saturation", min(10, max(0, result["adjustments"]["pressure_index"] * 9))),
    ]
    return pd.DataFrame(components, columns=["Risk Driver", "Score"])


def generate_recommendations(result: Dict[str, Any], inputs: CampaignInputs) -> Tuple[str, str, List[str]]:
    insights: List[str] = []
    recommendations: List[str] = []

    if result["cac"] > inputs.target_cac:
        insights.append("Projected acquisition cost is above target.")
        recommendations.append("Tighten audience quality or improve post-click efficiency before scaling.")

    if result["roas"] < inputs.target_roas:
        insights.append("Projected ROAS is below the return threshold.")
        recommendations.append("Improve creative-message fit, offer quality, or landing page performance.")

    if result["frequency_pressure"] > 1.0:
        insights.append("Frequency is above the modeled benchmark cap, increasing fatigue risk.")
        recommendations.append("Broaden audience reach, refresh creatives, or reduce budget concentration.")

    if inputs.objective == "Lead generation" and result["conversion_rate"] < 0.03:
        insights.append("Lead capture efficiency looks weak for this setup.")
        recommendations.append("Simplify the form, sharpen the offer, and improve trust signals on the page.")

    if inputs.objective == "Conversions" and result["conversion_rate"] < 0.02:
        insights.append("Post-click conversion efficiency is under pressure.")
        recommendations.append("Improve checkout clarity, price framing, or offer relevance.")

    if inputs.objective == "App installs" and result["conversion_rate"] < 0.015:
        insights.append("Install efficiency looks weaker than expected.")
        recommendations.append("Improve creative-to-store consistency and app store readiness.")

    if result["profit"] < 0:
        insights.append("The campaign is not expected to be profitable under current conditions.")
        recommendations.append("Start with a smaller validation budget before scaling up.")

    if not insights:
        insights.append("The modeled economics look healthy relative to CAC, ROAS, and audience pressure.")
        recommendations.append("Launch with tight monitoring and scale gradually if actuals stay close to the model.")

    if result["risk_score"] >= 70:
        verdict = "High risk"
        bottleneck = "Economic efficiency is under pressure from cost, weak return, or audience saturation."
    elif result["risk_score"] >= 40:
        verdict = "Moderate risk"
        bottleneck = "The campaign can work, but it needs disciplined execution and monitoring."
    else:
        verdict = "Healthy"
        bottleneck = "The projected setup looks efficient and manageable."

    recommendations.extend([
        "Monitor CTR, CVR, CAC, and frequency daily against model expectations.",
        "Use the budget curve to identify where incremental efficiency starts flattening.",
    ])

    deduped: List[str] = []
    for rec in recommendations:
        if rec not in deduped:
            deduped.append(rec)

    summary = bottleneck + " " + " ".join(insights[:2])
    return verdict, summary, deduped[:5]


def formulas_reference(result: Dict[str, Any]) -> List[str]:
    assumptions = result.get("model_assumptions", {})
    pricing_model = result.get("pricing_model", "cpm")
    formulas = [
        f"Estimated CTR = {assumptions.get('ctr', 0):.2%}",
        f"Estimated CVR = {assumptions.get('cvr', 0):.2%}",
        f"Reachable audience ratio = {assumptions.get('reachable_ratio', 0):.1%}",
    ]
    if pricing_model == "cpm":
        formulas.append(f"Estimated CPM = ${assumptions.get('cpm', 0):.2f}")
        formulas.append(
            f"Impressions = (Spend / Effective CPM) × 1000 = ({result['spend_used']:.0f} / {max(result['cpm'], 1e-9):.2f}) × 1000"
        )
    else:
        formulas.append(f"Estimated CPC = ${assumptions.get('cpc', 0):.2f}")
        formulas.append(
            f"Clicks = Spend / Effective CPC = {result['spend_used']:.0f} / {max(result['cpc'], 1e-9):.2f}"
        )
        formulas.append(
            f"Impressions = Clicks / Effective CTR = {result['clicks']:.0f} / {max(result['ctr'], 1e-9):.2%}"
        )

    formulas.extend([
        f"Conversions = Clicks × Effective CVR = {result['clicks']:.0f} × {result['conversion_rate']:.2%}",
        f"CAC = Spend / Conversions = {result['spend_used']:.0f} / {max(result['conversions'], 1e-9):.2f}",
        f"Revenue = Conversions × Realized Value = {result['conversions']:.2f} × {result['revenue_per_conversion']:.2f}",
        f"ROAS = Revenue / Spend = {result['revenue']:.2f} / {max(result['spend_used'], 1e-9):.2f}",
    ])
    return formulas
