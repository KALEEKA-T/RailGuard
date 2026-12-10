from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from railguard.twin import ASSETS, LINKS, SCENARIOS, apply_event, build_scenario, initial_twin_state

st.set_page_config(page_title="RailGuard | Railway Digital Twin", page_icon="🚆", layout="wide")
st.markdown("""
<style>
.block-container {padding-top:1.1rem;padding-bottom:2rem}
[data-testid="stMetric"]{background:rgba(90,110,140,.10);padding:12px;border-radius:12px}
div.stButton>button{border-radius:9px;font-weight:600}
</style>
""", unsafe_allow_html=True)

st.title("🚆 RailGuard")
st.caption("INTERACTIVE RAILWAY DIGITAL TWIN · CYBER DEFENCE SIMULATOR")
st.warning("SIMULATION ONLY — fictional assets and synthetic events. No live railway, signalling, train-control, or OT systems are connected or modified.")

# All simulation state is held in the Streamlit session and resettable.
if "twin_state" not in st.session_state:
    st.session_state.twin_state = initial_twin_state()
if "scenario_events" not in st.session_state:
    st.session_state.scenario_events = []
if "scenario_cursor" not in st.session_state:
    st.session_state.scenario_cursor = 0
if "event_history" not in st.session_state:
    st.session_state.event_history = []
if "scenario_name" not in st.session_state:
    st.session_state.scenario_name = "Mixed incident"

asset_by_id = {a["id"]: a for a in ASSETS}
asset_by_service = {a["service"]: a for a in ASSETS}

def reset_simulation():
    st.session_state.twin_state = initial_twin_state()
    st.session_state.scenario_events = []
    st.session_state.scenario_cursor = 0
    st.session_state.event_history = []

def advance_one():
    cursor = st.session_state.scenario_cursor
    events = st.session_state.scenario_events
    if cursor < len(events):
        event = events[cursor]
        st.session_state.twin_state = apply_event(st.session_state.twin_state, event)
        st.session_state.event_history.append(event)
        st.session_state.scenario_cursor += 1

with st.sidebar:
    st.header("Scenario controls")
    selected_scenario = st.selectbox("Scenario profile", list(SCENARIOS), index=list(SCENARIOS).index(st.session_state.scenario_name) if st.session_state.scenario_name in SCENARIOS else 0)
    seed = st.number_input("Reproducibility seed", min_value=1, max_value=99999, value=42, step=1)
    st.caption("Choose a profile, start it, then advance one event at a time or play the complete sequence.")
    start_col, reset_col = st.columns(2)
    if start_col.button("▶ Start / restart", use_container_width=True):
        reset_simulation()
        st.session_state.scenario_name = selected_scenario
        st.session_state.scenario_events = build_scenario(selected_scenario, int(seed))
        st.rerun()
    if reset_col.button("↺ Reset", use_container_width=True):
        reset_simulation()
        st.rerun()
    st.divider()
    st.subheader("Playback")
    next_col, all_col = st.columns(2)
    if next_col.button("Step event", use_container_width=True, disabled=not st.session_state.scenario_events or st.session_state.scenario_cursor >= len(st.session_state.scenario_events)):
        advance_one()
        st.rerun()
    if all_col.button("Run all", use_container_width=True, disabled=not st.session_state.scenario_events or st.session_state.scenario_cursor >= len(st.session_state.scenario_events)):
        while st.session_state.scenario_cursor < len(st.session_state.scenario_events):
            advance_one()
        st.rerun()
    st.progress(
        st.session_state.scenario_cursor / max(1, len(st.session_state.scenario_events)),
        text=f"Scenario progress: {st.session_state.scenario_cursor}/{len(st.session_state.scenario_events)} events",
    )
    st.caption("Playback is event-driven: each click advances the simulated timeline. It does not generate real network traffic.")

state = st.session_state.twin_state
total_alerts = sum(v["alert_count"] for v in state.values())
investigated = sum(v["status"] == "Under investigation" for v in state.values())
degraded = sum(v["status"] == "Degraded" for v in state.values())
m1,m2,m3,m4 = st.columns(4)
m1.metric("Fictional assets", len(ASSETS))
m2.metric("Events applied", total_alerts)
m3.metric("Degraded assets", degraded)
m4.metric("Under investigation", investigated)

twin_tab, events_tab, assets_tab = st.tabs(["🗺️ Live twin", "🚨 Event timeline", "🧩 Asset inventory"])

with twin_tab:
    st.subheader("Railway network topology")
    st.caption(f"Active scenario: **{st.session_state.scenario_name if st.session_state.scenario_events else 'Baseline / idle'}** · Green = healthy · Amber = degraded · Red = under investigation")
    fig = go.Figure()
    for source, target in LINKS:
        a,b = asset_by_id[source],asset_by_id[target]
        fig.add_trace(go.Scatter(x=[a["x"],b["x"]],y=[a["y"],b["y"]],mode="lines",line=dict(color="#64748b",width=3),hoverinfo="skip",showlegend=False))
    color_map = {"Healthy":"#16a34a","Degraded":"#f59e0b","Under investigation":"#dc2626"}
    for asset in ASSETS:
        current = state[asset["id"]]
        fig.add_trace(go.Scatter(
            x=[asset["x"]],y=[asset["y"]],mode="markers+text",
            marker=dict(size=38,color=color_map[current["status"]],line=dict(color="white",width=2)),
            text=[asset["name"]],textposition="bottom center",
            customdata=[[asset["kind"],asset["criticality"],current["status"],current["risk"],current["alert_count"],current["last_event"]]],
            hovertemplate="<b>%{text}</b><br>Type: %{customdata[0]}<br>Criticality: %{customdata[1]}<br>Status: %{customdata[2]}<br>Risk: %{customdata[3]}/100<br>Alerts: %{customdata[4]}<br>%{customdata[5]}<extra></extra>",
            showlegend=False))
    fig.update_layout(height=540,margin=dict(l=10,r=10,t=15,b=10),xaxis=dict(visible=False),yaxis=dict(visible=False),plot_bgcolor="rgba(0,0,0,0)",paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig,use_container_width=True)
    st.markdown("**Status legend:** 🟢 Healthy &nbsp;&nbsp; 🟠 Degraded &nbsp;&nbsp; 🔴 Under investigation",unsafe_allow_html=True)
    selected_asset = st.selectbox("Inspect an asset", [a["name"] for a in ASSETS])
    asset = next(a for a in ASSETS if a["name"] == selected_asset)
    current = state[asset["id"]]
    x1,x2,x3,x4 = st.columns(4)
    x1.metric("Status",current["status"])
    x2.metric("Criticality",asset["criticality"].title())
    x3.metric("Risk score",f'{current["risk"]}/100')
    x4.metric("Alerts",current["alert_count"])
    st.write(f'**Asset type:** {asset["kind"]} · **Mapped service:** {asset["service"]}')
    st.write(f'**Latest activity:** {current["last_event"]}')

with events_tab:
    st.subheader("Scenario event timeline")
    if not st.session_state.event_history:
        st.info("No events applied yet. Select a scenario and press Start / restart, then Step event or Run all.")
    else:
        history = pd.DataFrame(st.session_state.event_history)
        st.dataframe(history[["timestamp","event_id","asset_name","category","severity","risk_delta","source","evidence"]],use_container_width=True,hide_index=True)
        latest = st.session_state.event_history[-1]
        st.warning(f'Latest simulated event: {latest["category"]} on {latest["asset_name"]} · {latest["severity"]}')
    if st.session_state.scenario_events:
        st.caption("The complete scenario plan is synthetic. Only events advanced in playback are applied to asset state.")

with assets_tab:
    inventory = []
    for asset in ASSETS:
        current = state[asset["id"]]
        inventory.append({"Asset":asset["name"],"Type":asset["kind"],"Criticality":asset["criticality"].title(),"Status":current["status"],"Risk":current["risk"],"Alerts":current["alert_count"]})
    st.dataframe(pd.DataFrame(inventory),use_container_width=True,hide_index=True)

st.divider()
st.caption("RailGuard research prototype · Local session state · Simulated response only · No live network access or operational control.")
