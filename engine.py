"""Deterministic analysis of synthetic observations."""
import re
from datetime import datetime, timedelta, timezone

OBJECTS = {"person": "person", "truck": "truck", "car": "car", "smoke": "smoke"}
ZONES = ("main gate", "garage", "yard")

def scenario(name="night watch"):
    start = datetime(2026, 12, 1, 0 if name == "night watch" else 12, tzinfo=timezone.utc)
    descriptions = (
        ["Person P1 standing at main gate"] * 5 + ["Person P1 leaves main gate",
         "Blue truck T1 enters garage", "Blue truck T1 at garage",
         "Empty yard", "Blue truck T1 enters garage", "Smoke S1 at yard"]
        if name == "night watch" else
        ["Car C1 enters main gate", "Car C1 at main gate", "Car C1 at garage",
         "Empty yard", "Person P2 at yard"])
    return [{"id": i + 1, "timestamp": (start + timedelta(seconds=i*15)).isoformat(),
             "description": d, "latitude": 19.12, "longitude": 72.99,
             "altitude": 0.0, "battery": 92-i}
            for i, d in enumerate(descriptions)]

def extract(description):
    lower = description.lower()
    kind = next((v for k, v in OBJECTS.items() if re.search(r'\b'+k+r'\b', lower)), None)
    identity = re.search(r'\b([ptcs]\d+)\b', lower)
    zone = next((z for z in ZONES if z in lower), "unknown")
    activity = "leaves" if "leaves" in lower else "enters" if "enters" in lower else "present"
    if not kind or not identity:
        return None
    return {"kind": kind, "identity": identity.group(1).upper(), "zone": zone, "activity": activity}

def analyze(frames):
    """Frames must be time ordered. Close tracks on absence or zone change."""
    events, alerts, active, basic = [], [], {}, []
    for frame in frames:
        observation = extract(frame["description"])
        present = set()
        if observation:
            o = observation
            key = (o["identity"], o["zone"])
            if o["activity"] != "leaves":
                present.add(key)
                basic.append({"frame_id": frame["id"], **o})
                if key not in active:
                    event = {**o, "start": frame["timestamp"], "end": frame["timestamp"],
                             "first_frame": frame["id"], "last_frame": frame["id"]}
                    events.append(event)
                    active[key] = event
                event = active[key]
                event.update(end=frame["timestamp"], last_frame=frame["id"])
                elapsed = (datetime.fromisoformat(event["end"]) - datetime.fromisoformat(event["start"])).total_seconds()
                hour = datetime.fromisoformat(frame["timestamp"]).hour
                reason = None
                if o["kind"] == "person" and o["zone"] == "main gate" and (hour < 6 or hour >= 22) and elapsed >= 60:
                    reason = "Person at main gate for at least 60 seconds during quiet hours"
                elif o["kind"] == "smoke":
                    reason = "Simulated smoke detected; review for fire risk"
                if reason and not event.get("alerted"):
                    alerts.append({"timestamp": frame["timestamp"], "reason": reason,
                                   "frame_id": frame["id"], "identity": o["identity"]})
                    event["alerted"] = True
        for key in list(active):
            if key not in present:
                del active[key]
    return events, alerts, basic
