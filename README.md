# 📊 telemetry-sdk

> Opt-in telemetry for Daniel's projects. Default off, no content, ever.

## 🚀 Quickstart (5 minutes)
1. Pick your language folder: `python/`, `js/`, `dart/`, `java/`.
2. Copy the SDK file into your project.
3. Create the client with `opt_in=False` (default).
4. Only enable after explicit user consent in your app settings.
5. Send buckets and counters, never content.

## 🔒 Rules
- Default AUS. Senden nur mit ausdruecklichem Opt-in.
- Verboten und technisch gefiltert: Passwoerter, API-Keys, Tokens,
  Prompts, Dokumentinhalte, IPs, Hostnames, Usernames, E-Mails,
  Pfade, URLs, Titel.
- Install-ID nur als Hash.
- Collector aggregiert Zaehler, keine Rohdaten-Halde.

## 🧩 Supported
Python · JavaScript · TypeScript · Dart · Java

## 📚 Resources
- `docs/schema.md` event schema
- `collector/collector.py` minimal aggregating collector
