from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from railguard.detector import analyse_dataframe
from railguard.simulator import generate_traffic

st.set_page_config(page_title="RailGuard | Railway Network SOC", page_icon="🚆", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: rgba(90,110,140,.10); padding: 14px; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

st.title("🚆 RailGuard")
st.caption("INTELLIGENT RAILWAY NETWORK INTRUSION DETECTION SYSTEM · SIMULATED ENVIRONMENT")

with st.sidebar:
    st.header("SOC Controls")
    row_count = st.slider("Simulated flow records", 50, 1000, 250, 50)
    seed = st.number_input("Scenario seed", min_value=1, max_value=99999, value=42)
    st.info("Offline simulation only. No live railway systems are contacted.")
    uploaded = st.file_uploader("Optional flow CSV", type=["csv"])

if uploaded:
    try:
        raw = pd.read_csv(uploaded)
        required = {"source_ip", "destination_ip", "protocol", "duration", "packets", "connections", "failed_logins", "asset", "criticality"}
        missing = required - set(raw.columns)
        if missing:
            st.error("CSV is missing required columns: " + ", ".join(sorted(missing)))
            st.stop()
        if "timestamp" not in raw.columns:
            raw["timestamp"] = pd.Timestamp.now(tz="UTC")
    except Exception as exc:
        st.error(f"Could not read CSV: {exc}")
        st.stop()
else:
    raw = generate_traffic(int(row_count), int(seed))

data = analyse_dataframe(raw)
alerts = data[data["is_alert"]]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Flows analysed", f"{len(data):,}")
c2.metric("Rule alerts", f"{len(alerts):,}")
c3.metric("Critical alerts", int((alerts["severity"] == "Critical").sum()))
c4.metric("Mean risk score", f"{data['risk_score'].mean():.1f}/100")

left, right = st.columns([1.2, 1])
with left:
    st.subheader("Traffic classification")
    counts = data["predicted_category"].value_counts().rename_axis("category").reset_index(name="flows")
    st.plotly_chart(px.bar(counts, x="category", y="flows", color="category", title="Rule-engine classifications"), use_container_width=True)
with right:
    st.subheader("Protocol distribution")
    protocols = data["protocol"].value_counts().rename_axis("protocol").reset_index(name="flows")
    st.plotly_chart(px.pie(protocols, names="protocol", values="flows", hole=.55), use_container_width=True)

st.subheader("Asset risk overview")
asset_risk = data.groupby(["asset", "criticality"], as_index=False)["risk_score"].mean().sort_values("risk_score", ascending=False)
st.plotly_chart(px.bar(asset_risk, x="asset", y="risk_score", color="criticality", range_y=[0, 100]), use_container_width=True)

st.subheader("Incident queue")
if alerts.empty:
    st.success("No rule alerts in the selected data.")
else:
    show_cols = ["timestamp", "source_ip", "destination_ip", "protocol", "asset", "predicted_category", "severity", "risk_score", "findings"]
    st.dataframe(alerts[show_cols].sort_values("risk_score", ascending=False), use_container_width=True, hide_index=True)

with st.expander("Inspect all simulated / uploaded traffic"):
    st.dataframe(data, use_container_width=True, hide_index=True)

csv = data.to_csv(index=False).encode("utf-8")
st.download_button("Download analysed traffic CSV", csv, "railguard_analysis.csv", "text/csv")
st.caption("Research prototype: heuristic alerts are not proof of compromise. Validate thresholds against labelled data before operational interpretation.")
