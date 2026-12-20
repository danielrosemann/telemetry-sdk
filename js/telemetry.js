const FORBIDDEN = ["password", "api_key", "token", "secret", "prompt", "content", "ip", "hostname", "username", "email", "path", "url"];

function clean(props) {
  const out = {};
  for (const [key, value] of Object.entries(props || {})) {
    if (FORBIDDEN.some((bad) => key.toLowerCase().includes(bad))) continue;
    if (typeof value === "number" || typeof value === "boolean") out[key] = value;
    else if (typeof value === "string" && value.length <= 40 && !value.includes(" ")) out[key] = value;
  }
  return out;
}

export function createTelemetry({ app, version, endpoint, optIn }) {
  const queue = [];
  return {
    event(name, props) {
      if (!optIn) return false;
      queue.push({ app, version, event: name.slice(0, 60), props: clean(props), ts: Math.floor(Date.now() / 1000) });
      return true;
    },
    modelUsed(model, sizeBucket, latencyBucket) {
      return this.event("model_used", { model, size_bucket: sizeBucket, latency_bucket: latencyBucket });
    },
    async flush() {
      if (!optIn || !endpoint || !queue.length) return 0;
      const body = JSON.stringify({ events: queue.splice(0) });
      const res = await fetch(endpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body });
      return res.ok ? JSON.parse(body).events.length : 0;
    },
    queue,
  };
}
