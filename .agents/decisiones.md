# Decisiones

- 2026-12-21 — Dominio `airq-api`: API de lecturas sintéticas de calidad del aire (La Palma) para conectar el lab con experiencia real de monitorización ambiental (`co2-scraper`), manteniendo cero dependencias externas en runtime.
- 2026-12-21 — Separación de puertos: API pública en `:8080` y `/healthz`, `/readyz`, `/metrics`, `/admin/fault` en `:8081` para no exponer métricas ni inyección de fallos en el Service público.
- 2026-12-21 — Protección de cardinalidad en `route` label: rutas desconocidas mapean a `unmatched`; buckets de latencia alineados con umbral SLO de `0.3s`.
