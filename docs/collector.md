# Collector endpoint

Run: `python3 collector/collector.py` (HOST/PORT env).
POST /ingest, GET /report, GET /health.
Aggregate only, forbidden fields dropped server-side,
max 200 events per request, 256 KB body cap.
Deploy later on VPS behind HTTPS; local default binds localhost.
Set TELEMETRY_ENDPOINT=https://.../ingest and TELEMETRY_OPT_IN=1
in producers to enable.
