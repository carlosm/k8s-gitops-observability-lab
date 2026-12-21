"""Prometheus RED metrics with low-cardinality route labels."""

from __future__ import annotations

from dataclasses import dataclass

from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram, generate_latest

# Aligned with the 300ms latency SLO so SLI calculation avoids bucket interpolation.
LATENCY_BUCKETS: tuple[float, ...] = (0.01, 0.025, 0.05, 0.1, 0.3, 0.5, 1.0, 2.5)


@dataclass
class AppMetrics:
    """Container for per-instance Prometheus metrics."""

    registry: CollectorRegistry
    http_requests_total: Counter
    http_request_duration_seconds: Histogram
    fault_injection_active: Gauge

    @classmethod
    def create(cls, registry: CollectorRegistry | None = None) -> AppMetrics:
        reg = registry or CollectorRegistry(auto_describe=True)
        requests_total = Counter(
            "http_requests_total",
            "Total HTTP requests served by the public API",
            labelnames=("method", "route", "status_code"),
            registry=reg,
        )
        duration_seconds = Histogram(
            "http_request_duration_seconds",
            "HTTP request latency in seconds on the public API",
            labelnames=("method", "route"),
            buckets=LATENCY_BUCKETS,
            registry=reg,
        )
        fault_active = Gauge(
            "airq_fault_injection_active",
            "1 when fault injection is enabled and actively injecting errors or latency",
            registry=reg,
        )
        return cls(
            registry=reg,
            http_requests_total=requests_total,
            http_request_duration_seconds=duration_seconds,
            fault_injection_active=fault_active,
        )

    def observe_request(self, method: str, route: str, status_code: int, duration: float) -> None:
        self.http_requests_total.labels(
            method=method,
            route=route,
            status_code=str(status_code),
        ).inc()
        self.http_request_duration_seconds.labels(
            method=method,
            route=route,
        ).observe(duration)

    def render(self) -> bytes:
        return generate_latest(self.registry)
