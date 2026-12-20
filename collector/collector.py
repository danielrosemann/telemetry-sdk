"""Minimaler Collector: nimmt Events, aggregiert, speichert keine Rohdaten
laenger als noetig. Nur stdlib."""
import json
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Store:
    def __init__(self):
        self.counts = Counter()
        self.installs = set()

    def ingest(self, events):
        for e in events:
            self.counts[(e.get("app"), e.get("event"))] += 1
            if e.get("install"):
                self.installs.add(e["install"])
        return len(events)

    def report(self):
        return {
            "installs": len(self.installs),
            "events": {f"{a}:{e}": c for (a, e), c in sorted(self.counts.items())},
        }


STORE = Store()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length) or b"{}")
        n = STORE.ingest(data.get("events", []))
        body = json.dumps({"ok": True, "ingested": n}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        body = json.dumps(STORE.report()).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8790), Handler).serve_forever()
