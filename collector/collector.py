"""Telemetry collector endpoint.

POST /ingest  {"events":[...]}  aggregate only, no raw storage.
GET  /report  aggregated counters.
GET  /health  {"ok": true}
Stdlib only. Bind via HOST/PORT env, default 127.0.0.1:8790.
Forbidden fields are dropped server-side too.
"""
import json, os, re
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FORBIDDEN = {"password","token","api_key","secret","prompt","content","ip","email","name","path"}
SAFE = re.compile(r"^[A-Za-z0-9_.:/-]{1,64}$")

class Store:
    def __init__(self):
        self.counts = Counter(); self.installs = set(); self.props = Counter()
    def ingest(self, events):
        n = 0
        for e in events[:200]:
            if not isinstance(e, dict): continue
            app, ev = str(e.get("app",""))[:64], str(e.get("event",""))[:64]
            if not SAFE.match(app) or not SAFE.match(ev): continue
            self.counts[(app, ev)] += 1; n += 1
            if e.get("install"): self.installs.add(str(e["install"])[:32])
            for k, v in (e.get("props") or {}).items():
                if k.lower() in FORBIDDEN: continue
                if isinstance(v, (bool, int, float)) or (isinstance(v, str) and SAFE.match(v)):
                    self.props[(app, ev, k, str(v))] += 1
        return n
    def report(self):
        return {"installs": len(self.installs),
                "events": {f"{a}:{e}": c for (a,e),c in sorted(self.counts.items())},
                "props": {f"{a}:{e}:{k}={v}": c for (a,e,k,v),c in sorted(self.props.items())}}

STORE = Store()

class Handler(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        if self.path != "/ingest": return self._json({"error":"not found"},404)
        try: length = int(self.headers.get("Content-Length",0))
        except ValueError: return self._json({"error":"bad content-length"},400)
        if length < 0: return self._json({"error":"bad content-length"},400)
        if length > 262144: return self._json({"error":"too large"},413)
        try: data = json.loads(self.rfile.read(length) or b"{}")
        except Exception: return self._json({"error":"invalid json"},400)
        if not isinstance(data, dict) or not isinstance(data.get("events",[]), list):
            return self._json({"error":"events must be a list"},400)
        self._json({"ok": True, "ingested": STORE.ingest(data.get("events",[]))})
    def do_GET(self):
        if self.path == "/health": return self._json({"ok": True})
        if self.path == "/report": return self._json(STORE.report())
        return self._json({"error":"not found"},404)
    def log_message(self,*args): pass

if __name__ == "__main__":
    host = os.environ.get("HOST","127.0.0.1"); port = int(os.environ.get("PORT","8790"))
    print(f"collector on {host}:{port}")
    ThreadingHTTPServer((host,port),Handler).serve_forever()
