# ADR-0006: Route Label Normalization (`unmatched` Guard)

Coalesce unknown FastAPI paths to `route="unmatched"` before Prometheus metric observation so scanners cannot trigger unbounded TSDB series explosions.
