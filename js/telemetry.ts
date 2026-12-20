// Opt-in telemetry, same schema as infra-pilot / ai-chat-webui.
// Default off. Never sends document content, titles, paths or URLs.
const FORBIDDEN = [
  "password", "api_key", "token", "secret", "prompt", "content",
  "title", "ip", "hostname", "username", "email", "path", "url",
];

type Props = Record<string, unknown>;

function clean(props: Props): Props {
  const out: Props = {};
  for (const [key, value] of Object.entries(props || {})) {
    if (FORBIDDEN.some((bad) => key.toLowerCase().includes(bad))) continue;
    if (typeof value === "number" || typeof value === "boolean") out[key] = value;
    else if (typeof value === "string" && value.length <= 40 && !value.includes(" ")) out[key] = value;
  }
  return out;
}

export interface TelemetryEvent {
  app: string;
  version: string;
  event: string;
  props: Props;
  ts: number;
}

export function createTelemetry(opts: {
  app: string;
  version: string;
  endpoint?: string;
  optIn?: boolean;
}) {
  const queue: TelemetryEvent[] = [];
  const optIn = opts.optIn === true;
  const api = {
    queue,
    event(name: string, props: Props = {}): boolean {
      if (!optIn) return false;
      queue.push({
        app: opts.app,
        version: opts.version,
        event: name.slice(0, 60),
        props: clean(props),
        ts: Math.floor(Date.now() / 1000),
      });
      return true;
    },
    // ed-docs specifics: format + size bucket only, never content/title.
    exported(format: string, sizeBucket: string): boolean {
      return api.event("exported", { format, size_bucket: sizeBucket });
    },
    async flush(): Promise<number> {
      if (!optIn || !opts.endpoint || queue.length === 0) return 0;
      const events = queue.splice(0);
      const res = await fetch(opts.endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ events }),
      });
      return res.ok ? events.length : 0;
    },
  };
  return api;
}
