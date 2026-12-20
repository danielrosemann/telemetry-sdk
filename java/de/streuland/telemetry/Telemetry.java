package de.streuland.telemetry;

import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Opt-in telemetry, same schema as infra-pilot / ai-chat-webui / ed-docs.
 * Default off: nothing is queued or sent unless optIn is explicitly true.
 * Never sends player names/UUIDs, chat, world or plot names, IPs or hostnames;
 * forbidden keys are filtered technically, not just by convention.
 * No producers are wired yet - that is a separate, explicit follow-up.
 */
public final class Telemetry {
    private static final String[] FORBIDDEN = {
        "password", "api_key", "token", "secret", "prompt", "content",
        "title", "ip", "hostname", "username", "player", "uuid",
        "email", "path", "url", "chat", "world", "plot"
    };

    private final String app;
    private final String version;
    private final String endpoint;
    private final boolean optIn;
    private final List<Map<String, Object>> queue = new ArrayList<>();

    public Telemetry(String app, String version, String endpoint, boolean optIn) {
        this.app = app;
        this.version = version;
        this.endpoint = endpoint;
        this.optIn = optIn;
    }

    /** Config-based factory: telemetry.opt-in defaults to false. */
    public static Telemetry fromConfig(String version, boolean optIn, String endpoint) {
        return new Telemetry("streuland", version, endpoint, optIn);
    }

    static Map<String, Object> clean(Map<String, Object> props) {
        Map<String, Object> out = new LinkedHashMap<>();
        if (props == null) return out;
        for (Map.Entry<String, Object> e : props.entrySet()) {
            String key = e.getKey().toLowerCase();
            boolean bad = false;
            for (String f : FORBIDDEN) if (key.contains(f)) { bad = true; break; }
            if (bad) continue;
            Object v = e.getValue();
            if (v instanceof Number || v instanceof Boolean) out.put(e.getKey(), v);
            else if (v instanceof String) {
                String s = (String) v;
                if (s.length() <= 40 && !s.contains(" ")) out.put(e.getKey(), s);
            }
        }
        return out;
    }

    public synchronized boolean event(String name, Map<String, Object> props) {
        if (!optIn) return false;
        Map<String, Object> ev = new LinkedHashMap<>();
        ev.put("app", app);
        ev.put("version", version);
        ev.put("event", name.length() > 60 ? name.substring(0, 60) : name);
        ev.put("props", clean(props));
        ev.put("ts", System.currentTimeMillis() / 1000L);
        queue.add(ev);
        return true;
    }

    /** streuland specifics: counts and buckets only, never who/where. */
    public boolean serverSnapshot(int playersOnlineBucket, int plotsBucket) {
        Map<String, Object> p = new LinkedHashMap<>();
        p.put("players_bucket", playersOnlineBucket);
        p.put("plots_bucket", plotsBucket);
        return event("server_snapshot", p);
    }

    public synchronized List<Map<String, Object>> queued() {
        return Collections.unmodifiableList(new ArrayList<>(queue));
    }

    /** Sends queued events as one JSON batch; returns count sent (0 if off). */
    public synchronized int flush() {
        if (!optIn || endpoint == null || endpoint.isEmpty() || queue.isEmpty()) return 0;
        List<Map<String, Object>> batch = new ArrayList<>(queue);
        queue.clear();
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(endpoint).openConnection();
            c.setRequestMethod("POST");
            c.setRequestProperty("Content-Type", "application/json");
            c.setDoOutput(true);
            c.setConnectTimeout(5000);
            c.setReadTimeout(5000);
            byte[] body = ("{\"events\":" + toJson(batch) + "}").getBytes(StandardCharsets.UTF_8);
            try (OutputStream os = c.getOutputStream()) { os.write(body); }
            int code = c.getResponseCode();
            return (code >= 200 && code < 300) ? batch.size() : 0;
        } catch (Exception ex) {
            return 0; // telemetry must never break the plugin
        }
    }

    private static String toJson(Object v) {
        if (v == null) return "null";
        if (v instanceof Number || v instanceof Boolean) return v.toString();
        if (v instanceof Map) {
            StringBuilder sb = new StringBuilder("{");
            boolean first = true;
            for (Map.Entry<?, ?> e : ((Map<?, ?>) v).entrySet()) {
                if (!first) sb.append(',');
                first = false;
                sb.append(toJson(String.valueOf(e.getKey()))).append(':').append(toJson(e.getValue()));
            }
            return sb.append('}').toString();
        }
        if (v instanceof List) {
            StringBuilder sb = new StringBuilder("[");
            boolean first = true;
            for (Object o : (List<?>) v) {
                if (!first) sb.append(',');
                first = false;
                sb.append(toJson(o));
            }
            return sb.append(']').toString();
        }
        return '"' + v.toString().replace("\\", "\\\\").replace("\"", "\\\"") + '"';
    }
}
