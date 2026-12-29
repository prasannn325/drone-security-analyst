# Architecture and experiment report

## Value and requirements
A property owner can review synthetic activity and prioritize unusual situations. The prototype extracts known objects and zones, groups continuous observations, and exposes explainable alerts and searchable frames.

## Pipeline
Synthetic descriptions and telemetry → deterministic extraction → context tracker → alert rules → SQLite → Streamlit replay, search and review.

Each observation carries a synthetic identity. Presence is grouped by identity and zone until absence or a leave observation. Quiet-hours gate presence of at least 60 seconds triggers a review alert. Smoke triggers immediate review. A new visit can trigger a new alert.

## Experiment
Night watch contains 11 frames. Per-frame processing produced 9 observations, while context tracking produced 4 events and 2 alerts. Day patrol contains 5 frames, 4 observations, 3 contextual events and no alerts. These are synthetic test results from the implemented scenarios. Automated tests check loitering, smoke, revisits, day behaviour and indexed search.

## Trade-offs and limitations
Regex extraction supports a small fixed vocabulary and one object per description. Identity is supplied in the text, so real tracking and visual recognition remain untested. A missing frame ends a track. Quiet hours use UTC in the simulation. Rule-based alerts require human review and do not establish intent. SQLite suits a small single-host demo. A larger deployment would need a durable ingestion queue, time-zone configuration, stronger tracking, access controls and monitoring.

## AI-assisted development
The user approved the proposed Python, SQLite and Streamlit design. Codex generated the initial extraction, tracker, storage, dashboard and tests. A syntax error in the initial tracker was corrected after compilation failed. Tests were then run. Add your own review comments and any changes you make here before submission. No additional user review is recorded yet.

## Next steps
Evaluate on annotated video with a real detector and tracker, measure false positives and missed events, and validate alert thresholds with property owners.
