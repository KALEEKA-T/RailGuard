from railguard.twin import apply_event, build_scenario, initial_twin_state

def test_scenario_generation_is_reproducible():
    assert build_scenario("Mixed incident", seed=9) == build_scenario("Mixed incident", seed=9)

def test_unknown_scenario_is_rejected():
    try:
        build_scenario("Not a scenario")
    except ValueError:
        return
    assert False, "Expected ValueError"

def test_event_changes_only_target_asset():
    state = initial_twin_state()
    event = build_scenario("Traffic surge (DoS-like)", seed=1)[0]
    updated = apply_event(state, event)
    assert updated[event["asset_id"]]["alert_count"] == 1
    assert updated[event["asset_id"]]["risk"] > 0
    untouched = [key for key in state if key != event["asset_id"]]
    assert all(updated[key] == state[key] for key in untouched)
    assert all(value["status"] == "Healthy" for value in state.values())

def test_risk_is_bounded_and_critical_status_visible():
    state = initial_twin_state()
    event = {"asset_id":"ops","risk_delta":150,"severity":"Critical","category":"U2R","evidence":"test"}
    updated = apply_event(state,event)
    assert updated["ops"]["risk"] == 100
    assert updated["ops"]["status"] == "Under investigation"
