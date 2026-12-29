import streamlit as st
from pathlib import Path
from engine import scenario
from storage import connect, load_scenario, results, search

st.set_page_config(page_title="Property Security Analyst", page_icon="🛡️", layout="wide")
st.title("Property Security Analyst")
st.caption("Civilian monitoring · Synthetic descriptions and telemetry · Rule-based analysis")
name = st.sidebar.selectbox("Scenario", ["night watch", "day patrol"])
# Separate databases per scenario retain the index across restarts.
data_dir = Path("data")
data_dir.mkdir(exist_ok=True)
db = connect(data_dir / (name.replace(" ", "_") + ".sqlite3"))
if not search(db):
    load_scenario(db, scenario(name))
events, alerts, basic = (results(db, k) for k in ("event", "alert", "basic"))
frames = search(db)
a,b,c,d = st.columns(4)
a.metric("Frames", len(frames))
b.metric("Per-frame observations", len(basic))
c.metric("Context events", len(events))
d.metric("Alerts", len(alerts))
replay, timeline, warnings, index, compare = st.tabs(["Replay", "Events", "Alerts", "Frame search", "Comparison"])
with replay:
    pos = st.slider("Frame", 1, len(frames), 1)
    f = frames[pos-1]
    st.info(f["description"])
    st.write(f["timestamp"])
    st.json({k:f[k] for k in ("latitude","longitude","altitude","battery")})
    st.caption("Text simulation. No camera imagery or computer vision is used.")
with timeline:
    st.dataframe(events, use_container_width=True)
with warnings:
    for alert in alerts:
        st.warning(f'{alert["timestamp"]} · {alert["reason"]} · Frame {alert["frame_id"]}')
    if not alerts:
        st.info("No alerts in this scenario.")
    st.caption("Recommendations require human review.")
with index:
    obj = st.selectbox("Object", ["", "person", "truck", "car", "smoke"])
    start = st.text_input("From UTC (ISO timestamp)", placeholder="2026-12-01T00:00:00+00:00")
    end = st.text_input("To UTC (ISO timestamp)", placeholder="2026-12-01T00:02:00+00:00")
    st.dataframe(search(db, obj, start, end), use_container_width=True)
with compare:
    st.write("Per-frame processing counts each visible observation. Context processing groups uninterrupted presence in a zone.")
    st.dataframe([{"Method":"Per frame","Records":len(basic)},
                  {"Method":"Context aware","Records":len(events)}], use_container_width=True)
    st.write("A return after absence starts a new event.")

st.subheader("Ask the index")
question = st.selectbox("Question", ["Summarize activity", "What objects appeared?", "What needs review?"])
if question == "Summarize activity":
    st.write(f"The simulation contains {len(events)} contextual visits and {len(alerts)} alerts.")
elif question == "What objects appeared?":
    st.write(", ".join(sorted({f["object"] for f in frames if f["object"]})) or "No objects.")
else:
    for alert in alerts:
        st.write(alert["reason"])
    if not alerts:
        st.write("No alerts to review.")
db.close()
