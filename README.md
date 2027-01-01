# telemetry-sdk

Opt-in telemetry for Daniel's projects: small SDKs in five languages that send buckets and counters, never content. Default off, always.

**What you need:** your language folder — `python/`, `js/`, `dart/` or `java/` — and explicit user consent in your app before anything is sent.

**Use it (5 minutes):**

1. Copy the SDK file for your language into your project.
2. Create the client with `opt_in=False` (the default).
3. Only enable it after explicit user consent in your app settings.
4. Send buckets and counters, never content.

**What actually runs today:** SDKs for Python, JavaScript, TypeScript, Dart and Java, wired into Daniel's projects with opt-in off everywhere, plus a minimal aggregating collector (`collector/collector.py`) that is not deployed. Nothing is live and nothing collects data today.

## Rules

- Default off. Sending only with explicit opt-in.
- Forbidden and technically filtered: passwords, API keys, tokens, prompts, document contents, IPs, hostnames, usernames, emails, paths, URLs, titles.
- Install ID only as a hash.
- The collector aggregates counters; it is not a raw-data dump.

## Resources

- `docs/schema.md` — event schema
- `collector/collector.py` — minimal aggregating collector

---

Built by Daniel Rosemann near Frankfurt. Issues and PRs welcome.
Voluntary support only, no SLAs. — Daniel
