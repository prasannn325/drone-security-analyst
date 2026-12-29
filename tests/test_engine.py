from engine import scenario, analyze, extract
from storage import connect, load_scenario, search, results

def test_night_loitering_and_smoke():
    events, alerts, basic = analyze(scenario())
    assert len(alerts) == 2
    assert alerts[0]["frame_id"] == 5
    assert len(events) < len(basic)

def test_return_is_new_visit():
    events, _, _ = analyze(scenario())
    assert len([e for e in events if e["identity"] == "T1"]) == 2

def test_day_no_alert():
    assert analyze(scenario("day patrol"))[1] == []

def test_unknown():
    assert extract("Empty yard") is None

def test_search_and_reload():
    db = connect(":memory:")
    load_scenario(db, scenario())
    assert len(search(db, "truck")) == 3
    assert len(search(db, "person", end="2026-12-01T00:00:15+00:00")) == 2
    load_scenario(db, scenario("day patrol"))
    assert len(search(db)) == 5
    assert results(db, "alert") == []
