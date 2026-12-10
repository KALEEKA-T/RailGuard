"""Explainable rule engine and asset-aware incident prioritization."""
from __future__ import annotations

import pandas as pd

CRITICALITY_WEIGHT = {"low": 1.0, "medium": 1.5, "high": 2.0, "critical": 2.5}

def analyse_flow(flow: dict) -> dict:
    """Return rule findings for one flow without performing network activity."""
    findings: list[str] = []
    category = "Normal"
    severity = "Low"

    if int(flow.get("packets", 0)) >= 1000 or int(flow.get("connections", 0)) >= 75:
        findings.append("Unusually high packet or connection volume (DoS heuristic)")
        category, severity = "DoS", "High"
    if int(flow.get("connections", 0)) >= 25 and int(flow.get("duration", 0)) <= 2:
        findings.append("Rapid connection fan-out (probe heuristic)")
        if category == "Normal":
            category, severity = "Probe", "Medium"
    if int(flow.get("failed_logins", 0)) >= 4:
        findings.append("Repeated failed authentication attempts (R2L heuristic)")
        if category == "Normal":
            category, severity = "R2L", "High"
    if int(flow.get("failed_logins", 0)) >= 1 and flow.get("privilege_event") is True:
        findings.append("Unexpected privilege transition (U2R heuristic)")
        category, severity = "U2R", "Critical"

    criticality = str(flow.get("criticality", "low")).lower()
    base = {"Low": 10, "Medium": 35, "High": 65, "Critical": 85}[severity]
    risk = min(100, round(base * CRITICALITY_WEIGHT.get(criticality, 1.0)))
    return {
        "predicted_category": category,
        "severity": severity,
        "risk_score": risk,
        "findings": findings or ["No configured rule triggered"],
        "is_alert": bool(findings),
    }

def analyse_dataframe(frame: pd.DataFrame) -> pd.DataFrame:
    """Apply rules to each row and append detection fields."""
    if frame.empty:
        return frame.assign(
            predicted_category=pd.Series(dtype="object"),
            severity=pd.Series(dtype="object"),
            risk_score=pd.Series(dtype="int64"),
            findings=pd.Series(dtype="object"),
            is_alert=pd.Series(dtype="bool"),
        )
    results = frame.apply(lambda row: analyse_flow(row.to_dict()), axis=1)
    return pd.concat([frame.reset_index(drop=True), pd.DataFrame(results.tolist())], axis=1)
