import json
import sqlite3
from engine import analyze, extract

def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS frames(id INTEGER PRIMARY KEY, timestamp TEXT, description TEXT,
        latitude REAL, longitude REAL, altitude REAL, battery INTEGER, object TEXT);
    CREATE INDEX IF NOT EXISTS frame_time ON frames(timestamp);
    CREATE INDEX IF NOT EXISTS frame_object ON frames(object);
    CREATE TABLE IF NOT EXISTS results(kind TEXT, payload TEXT);
    """)
    return db

def load_scenario(db, frames):
    events, alerts, basic = analyze(frames)
    with db:
        db.execute("DELETE FROM frames")
        db.execute("DELETE FROM results")
        for f in frames:
            observation = extract(f["description"])
            db.execute("INSERT INTO frames VALUES (?,?,?,?,?,?,?,?)",
                       (f["id"], f["timestamp"], f["description"], f["latitude"], f["longitude"],
                        f["altitude"], f["battery"], observation["kind"] if observation else None))
        for kind, rows in (("event", events), ("alert", alerts), ("basic", basic)):
            db.executemany("INSERT INTO results VALUES (?,?)", [(kind, json.dumps(r)) for r in rows])

def results(db, kind):
    return [json.loads(r[0]) for r in db.execute("SELECT payload FROM results WHERE kind=?", (kind,))]

def search(db, object_name="", start="", end=""):
    return [dict(r) for r in db.execute(
        "SELECT * FROM frames WHERE (?='' OR object=?) AND (?='' OR timestamp>=?) AND (?='' OR timestamp<=?) ORDER BY timestamp",
        (object_name, object_name, start, start, end, end))]
