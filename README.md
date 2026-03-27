# 📈 Growth Simulation Lab

A deterministic Streamlit app for campaign planning.

Users provide business context and campaign conditions. The app estimates media assumptions from public benchmarks, then simulates delivery, efficiency, saturation pressure, and risk.

---

## 🚀 Overview

Growth Simulation Lab is a **benchmark-based campaign planning tool**.

Instead of requiring manual input of media metrics like CTR, CPM, or CVR, it:
- Uses **category-level benchmark assumptions**
- Adjusts performance based on campaign conditions
- Simulates realistic outcomes for marketing campaigns

---

## 🧠 How It Works

The simulator follows a deterministic modeling pipeline:

### 1. Benchmark Selection
Based on:
- Business category
- Channel
- Campaign objective

### 2. Context Adjustment
Performance is adjusted using:
- Audience temperature
- Funnel quality
- Creative quality
- Saturation level

### 3. Delivery Simulation
Budget → Impressions → Clicks → Conversions

### 4. Performance Modeling
- Applies diminishing returns
- Models fatigue and saturation effects

### 5. Final Outputs
- CAC
- ROAS
- Revenue
- Profit
- Recovery time
- Risk score

---

## 🎯 Inputs

Users provide high-level business context:

- Business category  
- Campaign objective  
- Channel  
- Budget & duration  
- Audience size  
- Conversion value  
- Campaign conditions (audience, funnel, creative, saturation)  
- Target CAC / ROAS  

---

## 📊 Outputs

The simulator estimates:

- Impressions, clicks, conversions  
- CAC / CPA  
- ROAS  
- Revenue & profit  
- Recovery time  
- Risk score  

---

## 🛠️ Run Locally

pip install -r requirements.txt  
streamlit run app.py  

---

## 📁 Project Structure

- `app.py` — UI and page structure  
- `simulator.py` — modeling logic and benchmark system  
- `ui_components.py` — charts and formatting helpers  
- `styles.py` — custom UI styling  
- `.streamlit/config.toml` — dark theme configuration  
- `BENCHMARKS.md` — benchmark methodology and sources  

---

## 📌 Important Notes

- This is a **benchmark-driven simulator**, not a live data tool  
- All outputs are **model-based estimates**, not guaranteed results  
- Designed for:
  - Planning  
  - Directional forecasting  
  - Risk evaluation  

---

## 📚 Benchmark Sources

Benchmarks are derived from publicly available industry data, including:

- Google Ads industry benchmarks (WordStream / LocaliQ)  
- Meta Ads performance benchmarks  
- TikTok Ads benchmarks (WebFX)  
- LinkedIn Ads benchmarks  

See `BENCHMARKS.md` for full details.

---

## 👤 Author

**Parham Lilian**