# Property Security Analyst
A civilian property-monitoring prototype using synthetic text observations and telemetry. No real video, vision model or external AI service is used.

## Run locally
Use Python 3.12. From this directory

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
streamlit run app.py
```

On Windows activate with .venv\\Scripts\\Activate.ps1. Open http://localhost:8501.

## Docker
```bash
docker build -t property-analyst .
docker run --rm -p 8501:8501 -v analyst-data:/app/data property-analyst
```

## Dashboard
Choose night watch or day patrol. Scrub the replay slider, inspect events and alerts, search by object and ISO UTC timestamps, compare counts and try the preset questions. SQLite files live in data/. Each scenario has its own index.

## Hostinger deployment
Requires a Hostinger VPS with SSH access and Docker installed, or equivalent server access. A shared web hosting plan may not support a persistent Streamlit process. No VPS has been provisioned by this project.

Copy this project to the VPS using your authorized SSH account. Build the image there, then run it behind a configured HTTPS reverse proxy. For an existing proxy on the host, bind only to loopback

```bash
docker build -t property-analyst .
docker run -d --name property-analyst --restart unless-stopped -p 127.0.0.1:8501:8501 -v analyst-data:/app/data property-analyst
curl http://127.0.0.1:8501/_stcore/health
```

Configure your domain DNS to the VPS and your existing TLS reverse proxy to forward HTTP and WebSocket upgrades to 127.0.0.1:8501. Restrict administrative access. Verify HTTPS and dashboard interaction from an external browser. Back up the named volume if retaining data. Public access is intentional for the synthetic demo only. Add authentication and security review before real data. VPS costs and domain setup depend on your account.

## Files
- engine.py generates and analyzes scenarios.
- storage.py manages SQLite indexing and search.
- app.py provides the Streamlit dashboard.
- tests/ contains automated tests.
- docs/ contains the report and demo outline.
