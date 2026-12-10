from railguard.detector import analyse_flow, analyse_dataframe
from railguard.simulator import generate_traffic

def test_normal_flow_has_no_alert():
    result = analyse_flow({"packets": 30, "connections": 2, "duration": 10, "failed_logins": 0, "criticality": "low"})
    assert result["predicted_category"] == "Normal"
    assert result["is_alert"] is False

def test_dos_heuristic_triggers():
    result = analyse_flow({"packets": 2000, "connections": 100, "duration": 1, "failed_logins": 0, "criticality": "critical"})
    assert result["predicted_category"] == "DoS"
    assert result["risk_score"] <= 100
    assert result["is_alert"] is True

def test_privilege_event_triggers_u2r():
    result = analyse_flow({"packets": 20, "connections": 2, "duration": 3, "failed_logins": 1, "privilege_event": True, "criticality": "high"})
    assert result["predicted_category"] == "U2R"

def test_simulator_is_reproducible():
    a = generate_traffic(20, seed=7)
    b = generate_traffic(20, seed=7)
    assert a.equals(b)

def test_dataframe_adds_detection_columns():
    result = analyse_dataframe(generate_traffic(10, seed=1))
    assert {"predicted_category", "severity", "risk_score", "is_alert"}.issubset(result.columns)
