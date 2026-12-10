"""Domain logic for the isolated RailGuard railway digital twin.

All events are synthetic records. This module never opens sockets or changes host/network state.
"""
from __future__ import annotations

import random
from copy import deepcopy

ASSETS = [
    {"id": "ops", "name": "Central Operations Hub", "kind": "Operations", "criticality": "critical", "service": "Station Management Server", "x": 0.0, "y": 2.0},
    {"id": "north", "name": "North Station", "kind": "Station", "criticality": "medium", "service": "Passenger Information Display", "x": -2.5, "y": 0.7},
    {"id": "east", "name": "East Station", "kind": "Station", "criticality": "medium", "service": "Ticketing Service", "x": 2.5, "y": 0.7},
    {"id": "depot", "name": "Maintenance Depot", "kind": "Depot", "criticality": "high", "service": "Maintenance Workstation", "x": -1.8, "y": -1.5},
    {"id": "gateway", "name": "Telemetry Gateway", "kind": "Gateway", "criticality": "critical", "service": "Telemetry Gateway", "x": 1.8, "y": -1.5},
]
LINKS = [("ops", "north"), ("ops", "east"), ("ops", "depot"), ("ops", "gateway"), ("north", "depot"), ("east", "gateway")]

SCENARIOS = {
    "Mixed incident": [
        ("gateway", "DoS", "High", "Synthetic packet-volume surge"),
        ("north", "Probe", "Medium", "Synthetic rapid connection fan-out"),
        ("east", "R2L", "High", "Synthetic repeated authentication failures"),
        ("depot", "U2R", "Critical", "Synthetic unexpected privilege transition"),
        ("ops", "Probe", "Medium", "Synthetic unusual service discovery pattern"),
    ],
    "Traffic surge (DoS-like)": [
        ("gateway", "DoS", "High", "Synthetic packet-volume surge"),
        ("ops", "DoS", "Critical", "Synthetic connection-volume surge"),
        ("gateway", "DoS", "High", "Continued synthetic traffic surge"),
    ],
    "Reconnaissance (Probe-like)": [
        ("north", "Probe", "Medium", "Synthetic rapid connection fan-out"),
        ("east", "Probe", "Medium", "Synthetic service discovery pattern"),
        ("depot", "Probe", "High", "Synthetic maintenance-segment probing pattern"),
    ],
    "Authentication abuse (R2L-like)": [
        ("east", "R2L", "High", "Synthetic repeated authentication failures"),
        ("ops", "R2L", "Critical", "Synthetic repeated privileged-service login failures"),
    ],
    "Privilege anomaly (U2R-like)": [
        ("depot", "U2R", "Critical", "Synthetic unexpected privilege transition"),
        ("ops", "U2R", "Critical", "Synthetic privileged-session anomaly"),
    ],
}

def initial_twin_state() -> dict:
    """Return a fresh baseline state for all fictional assets."""
    return {
        asset["id"]: {
            "status": "Healthy",
            "risk": 0,
            "alert_count": 0,
            "last_event": "No scenario activity",
        }
        for asset in ASSETS
    }

def build_scenario(name: str, seed: int = 42) -> list[dict]:
    """Build a deterministic event sequence for a named synthetic scenario."""
    if name not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {name}")
    rng = random.Random(seed)
    events = []
    for index, (asset_id, category, severity, evidence) in enumerate(SCENARIOS[name], start=1):
        events.append({
            "event_id": f"RG-{seed:04d}-{index:02d}",
            "step": index,
            "asset_id": asset_id,
            "asset_name": next(a["name"] for a in ASSETS if a["id"] == asset_id),
            "category": category,
            "severity": severity,
            "risk_delta": rng.randint(12, 22) if severity == "Medium" else rng.randint(22, 34),
            "evidence": evidence,
            "timestamp": f"T+{index * 15:02d}s",
            "source": f"SIM-10.99.{rng.randint(1, 9)}.{rng.randint(10, 240)}",
        })
    return events

def apply_event(state: dict, event: dict) -> dict:
    """Apply one event to twin state; returns a new state without mutating input."""
    updated = deepcopy(state)
    asset_state = updated[event["asset_id"]]
    asset_state["alert_count"] += 1
    asset_state["risk"] = min(100, asset_state["risk"] + int(event["risk_delta"]))
    asset_state["status"] = "Degraded" if asset_state["risk"] < 80 else "Under investigation"
    if event["severity"] == "Critical":
        asset_state["status"] = "Under investigation"
    asset_state["last_event"] = f'{event["category"]}: {event["evidence"]}'
    return updated
