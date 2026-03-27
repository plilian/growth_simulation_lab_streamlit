CUSTOM_CSS = """
<style>
    .stApp {
        background: linear-gradient(180deg, #0b1020 0%, #0f172a 100%);
        color: #e5e7eb;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .hero-card {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 41, 59, 0.92));
        border: 1px solid rgba(255,255,255,0.08);
        padding: 1.8rem 1.8rem 1.6rem 1.8rem;
        border-radius: 24px;
        color: #f8fafc;
        box-shadow: 0 18px 50px rgba(2, 6, 23, 0.32);
        margin-bottom: 1.25rem;
    }

    .hero-title {
        font-size: 2.35rem;
        font-weight: 700;
        line-height: 1.1;
        margin-bottom: 0.45rem;
        letter-spacing: -0.02em;
        color: #f8fafc;
    }

    .hero-subtitle {
        font-size: 1.1rem;
        color: #cbd5e1;
        margin-bottom: 1rem;
    }

    .hero-desc {
        font-size: 0.98rem;
        color: #e2e8f0;
        max-width: 760px;
        line-height: 1.6;
    }

    .pill {
        display: inline-block;
        background: rgba(59, 130, 246, 0.18);
        color: #bfdbfe;
        border: 1px solid rgba(147, 197, 253, 0.24);
        border-radius: 999px;
        padding: 0.45rem 0.85rem;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }

    .section-card {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 22px;
        padding: 1.15rem 1.15rem 1rem 1.15rem;
        box-shadow: 0 10px 35px rgba(0, 0, 0, 0.22);
        margin-bottom: 1rem;
    }

    .section-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #f8fafc;
        margin-bottom: 0.35rem;
    }

    .section-subtitle {
        font-size: 0.92rem;
        color: #94a3b8;
        margin-bottom: 0.9rem;
    }

    .metric-card {
        background: linear-gradient(180deg, #111827 0%, #0f172a 100%);
        border: 1px solid #1f2937;
        border-radius: 18px;
        padding: 1rem;
        min-height: 122px;
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.18);
        margin-bottom: 0.9rem;
    }

    .metric-label {
        font-size: 0.82rem;
        color: #94a3b8;
        margin-bottom: 0.4rem;
        font-weight: 600;
        letter-spacing: 0.01em;
        text-transform: uppercase;
    }

    .metric-value {
        font-size: 1.55rem;
        color: #f8fafc;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin-bottom: 0.32rem;
    }

    .metric-help {
        font-size: 0.82rem;
        color: #94a3b8;
        line-height: 1.4;
    }

    .insight-box {
        background: linear-gradient(180deg, #020617 0%, #0f172a 100%);
        color: #f8fafc;
        padding: 1.25rem;
        border-radius: 22px;
        border: 1px solid rgba(255,255,255,0.08);
        min-height: 100%;
    }

    .insight-box h4 {
        margin-top: 0;
        margin-bottom: 0.4rem;
        font-size: 1.05rem;
        color: #f8fafc;
    }

    .insight-box p, .insight-box li {
        color: #cbd5e1;
        line-height: 1.55;
        font-size: 0.92rem;
    }

    .coming-soon-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
        gap: 0.9rem;
    }

    .coming-soon-card {
        background: #111827;
        border: 1px dashed #334155;
        border-radius: 20px;
        padding: 1rem;
        min-height: 130px;
    }

    .coming-soon-card h4 {
        margin: 0 0 0.4rem 0;
        color: #f8fafc;
    }

    .coming-soon-card p {
        margin: 0;
        color: #94a3b8;
        font-size: 0.9rem;
        line-height: 1.5;
    }

    .cta-card {
        background: linear-gradient(135deg, #111827 0%, #0f172a 100%);
        border: 1px solid #1f2937;
        border-radius: 22px;
        padding: 1.2rem;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.18);
    }

    .small-note {
        color: #94a3b8;
        font-size: 0.88rem;
    }

    [data-testid="stSidebar"] {
        background: #0b1220;
        border-right: 1px solid #1f2937;
    }

    [data-testid="stSidebar"] * {
        color: #e5e7eb !important;
    }

    .stMarkdown, .stText, label, p, h1, h2, h3, h4, h5, h6, span, div {
        color: inherit;
    }
</style>
"""
