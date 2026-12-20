"""Daniel Telemetry SDK: opt-in, datensparsam, keine Inhalte.

Regeln:
- Default AUS. Senden nur mit ausdruecklichem Opt-in.
- Niemals: Passwoerter, API-Keys, Prompts, Dokumentinhalte, IPs,
  Bildschirmaufnahmen, individuelle Infrastruktur-Configs.
- Nur aggregierbare Fakten: App, Version, OS-Familie, Feature-Zaehler,
  Dauer-Buckets, Fehlerklassen.
"""
import hashlib
import json
import os
import platform
import time
import urllib.request

FORBIDDEN = ("password", "api_key", "token", "secret", "prompt", "content",
             "ip", "hostname", "username", "email", "path", "url")


def _clean(props):
    out = {}
    for key, value in (props or {}).items():
        low = key.lower()
        if any(bad in low for bad in FORBIDDEN):
            continue
        if isinstance(value, (int, float, bool)):
            out[key] = value
        elif isinstance(value, str) and len(value) <= 40 and " " not in value:
            out[key] = value
    return out


class Telemetry:
    def __init__(self, app, version, endpoint=None, opt_in=False, install_id=None):
        self.app = app
        self.version = version
        self.endpoint = endpoint or os.environ.get("TELEMETRY_ENDPOINT", "")
        self.opt_in = bool(opt_in or os.environ.get("TELEMETRY_OPT_IN") == "1")
        raw = install_id or os.environ.get("TELEMETRY_INSTALL_ID", "")
        self.install_hash = hashlib.sha256(raw.encode()).hexdigest()[:16] if raw else None
        self.queue = []

    def event(self, name, props=None):
        if not self.opt_in:
            return False
        self.queue.append({
            "app": self.app,
            "version": self.version,
            "os": platform.system().lower(),
            "event": name[:60],
            "props": _clean(props),
            "install": self.install_hash,
            "ts": int(time.time()),
        })
        return True

    def flush(self):
        if not self.opt_in or not self.endpoint or not self.queue:
            return 0
        body = json.dumps({"events": self.queue}).encode()
        req = urllib.request.Request(self.endpoint, data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            sent = len(self.queue)
            self.queue = []
            return sent if resp.status < 300 else 0
