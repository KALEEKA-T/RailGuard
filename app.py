from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

from railguard.detector import analyse_dataframe
from railguard.simulator import generate_traffic

st.set_page_config(page_title="RailGuard | Digital Twin", page_icon="🚆", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.2rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: rgba(90,110,140,.10); padding: 12px; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

st.title("🚆 RailGuard")
st.caption("RAILWAY DIGITAL TWIN · CYBER DEFENCE SIMULATION · FICTIONAL ENVIRONMENT")
st.warning("SIMULATION ONLY — this twin is fictional and has no connection to live railway signalling, train-control, or OT systems.")

ASSETS = [
    {"id":"hub","name":"Central Operations Hub","type":"Operations","criticality":"critical","x":0,"y":2.0,"maps":"Station Management Server"},
    {"id":"north","name":"North Station","type":"Station","criticality":"medium","x":-2.4,"y":1.0,"maps":"Passenger Information Display"},
    {"id":"east","name":"East Station","type":"Station","criticality":"medium","x":2.4,"y":1.0,"maps":"Ticketing Service"},
    {"id":"depot","name":"Maintenance Depot","type":"Depot","criticality":"high","x":-1.8,"y":-1.2,"maps":"Maintenance Workstation"},
    {"id":"gateway","name":"Telemetry Gateway","type":"Gateway","criticality":"critical","x":1.8,"y":-1.2,"maps":"Telemetry Gateway"},
]
LINKS = [("hub","north"),("hub","east"),("hub","depot"),("hub","gateway"),("north","depot"),("east","gateway")]

with st.sidebar:
    st.header("Scenario controls")
    row_count = st.slider("Synthetic events", 50, 1000, 250, 50)
    seed = st.number_input("Scenario seed", min_value=1, max_value=99999, value=42)
    if st.button("↻ Regenerate scenario", use_container_width=True):
        st.session_state["railguard_seed"] = int(seed)
        st.session_state["railguard_rows"] = int(row_count)
    st.caption("All events are generated locally. No packets are transmitted.")
    uploaded = st.file_uploader("Optional normalized flow CSV", type=["csv"])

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
alerts = data[data["is_alert"]].copy()

asset_risk = data.groupby("asset")["risk_score"].mean().to_dict()
asset_alerts = alerts.groupby("asset").size().to_dict() if not alerts.empty else {}

def node_risk(asset_name: str) -> float:
    return float(asset_risk.get(asset_name, 0))

def risk_color(score: float) -> str:
    if score >= 75: return "#dc2626"
    if score >= 40: return "#f59e0b"
    if score > 0: return "#0ea5e9"
    return "#16a34a"

# Main navigation: digital twin first, supporting investigation second.
twin_tab, incidents_tab, traffic_tab = st.tabs(["🗺️ Railway Digital Twin", "🚨 Incident Investigation", "📡 Traffic Explorer"])

with twin_tab:
    st.subheader("Fictional railway network")
    st.caption("Select an asset below the topology to inspect its simulated health and connected services.")
    fig = go.Figure()
    asset_lookup = {a["id"]:a for a in ASSETS}
    for source, target in LINKS:
        a, b = asset_lookup[source], asset_lookup[target]
        fig.add_trace(go.Scatter(x=[a["x"],b["x"]], y=[a["y"],b["y"]], mode="lines", line=dict(color="#64748b",width=3), hoverinfo="skip", showlegend=False))
    for asset in ASSETS:
        score = node_risk(asset["maps"])
        fig.add_trace(go.Scatter(
            x=[asset["x"]], y=[asset["y"]], mode="markers+text",
            marker=dict(size=34, color=risk_color(score), line=dict(color="white",width=2)),
            text=[asset["name"]], textposition="bottom center",
            customdata=[[asset["id"],asset["type"],asset["criticality"],asset["maps"],score,asset_alerts.get(asset["maps"],0)]],
            hovertemplate="<b>%{text}</b><br>Type: %{customdata[1]}<br>Criticality: %{customdata[2]}<br>Mean risk: %{customdata[4]:.1f}/100<br>Alerts: %{customdata[5]}<extra></extra>",
            name=asset["type"], showlegend=False
        ))
    fig.update_layout(height=520, margin=dict(l=10,r=10,t=10,b=10), xaxis=dict(visible=False), yaxis=dict(visible=False), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("**Asset state legend**")
    st.markdown("🟢 Low / no detected risk &nbsp;&nbsp; 🟠 Elevated risk &nbsp;&nbsp; 🔴 High risk &nbsp;&nbsp; 🔵 Observed activity", unsafe_allow_html=True)

    selected = st.selectbox("Inspect railway asset", [a["name"] for a in ASSETS])
    asset = next(a for a in ASSETS if a["name"] == selected)
    score = node_risk(asset["maps"])
    matching = data[data["asset"] == asset["maps"]]
    m1,m2,m3 = st.columns(3)
    m1.metric("Asset criticality", asset["criticality"].title())
    m2.metric("Mean simulated risk", f"{score:.1f}/100")
    m3.metric("Related alerts", int(asset_alerts.get(asset["maps"],0)))
    st.write(f"**Asset type:** {asset['type']}  ·  **Mapped service:** {asset['maps']}")
    st.dataframe(matching.tail(8), use_container_width=True, hide_index=True)

with incidents_tab:
    st.subheader("Detection and investigation queue")
    k1,k2,k3 = st.columns(3)
    k1.metric("Events analysed", f"{len(data):,}")
    k2.metric("Alerts raised", f"{len(alerts):,}")
    k3.metric("Critical alerts", int((alerts["severity"] == "Critical").sum()))
    if alerts.empty:
        st.success("No rule alerts in this scenario.")
    else:
        show_cols = ["timestamp","source_ip","destination_ip","protocol","asset","predicted_category","severity","risk_score","findings"]
        st.dataframe(alerts[show_cols].sort_values("risk_score",ascending=False),use_container_width=True,hide_index=True)
        options = alerts.index.tolist()
        chosen = st.selectbox("Choose an alert to inspect", options, format_func=lambda i: f"{alerts.loc[i,'predicted_category']} · {alerts.loc[i,'source_ip']} → {alerts.loc[i,'asset']} · risk {alerts.loc[i,'risk_score']}")
        event = alerts.loc[chosen]
        st.markdown("#### Evidence")
        st.write(f"**Detection:** {event['predicted_category']}  ·  **Severity:** {event['severity']}  ·  **Risk:** {event['risk_score']}/100")
        for finding in event["findings"]:
            st.write(f"- {finding}")
        st.info("This is a simulated rule finding, not confirmation of a real compromise.")

with traffic_tab:
    st.subheader("Synthetic traffic explorer")
    left,right = st.columns(2)
    with left:
        counts = data["predicted_category"].value_counts().rename_axis("category").reset_index(name="events")
        st.plotly_chart(px.bar(counts,x="category",y="events",color="category",title="Rule-engine classifications"),use_container_width=True)
    with right:
        protocols = data["protocol"].value_counts().rename_axis("protocol").reset_index(name="events")
        st.plotly_chart(px.pie(protocols,names="protocol",values="events",hole=.55,title="Protocol mix"),use_container_width=True)
    st.dataframe(data,use_container_width=True,hide_index=True)
    st.download_button("Download analysed event CSV",data.to_csv(index=False).encode("utf-8"),"railguard_events.csv","text/csv")

st.caption("Research prototype · Synthetic railway topology · No live network integration · Heuristic alerts require validation.")
