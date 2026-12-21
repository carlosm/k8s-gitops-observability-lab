"""Verify Prometheus scrapes airq-api metrics and records expected labels."""

from __future__ import annotations

import httpx

from conftest import port_forward, wait_until


def test_prometheus_scrapes_airq_api() -> None:
    with (
        port_forward("apps", "svc/airq-api", 18080, 8080) as api_url,
        port_forward("monitoring", "svc/kube-prometheus-stack-prometheus", 19090, 9090) as prom_url,
    ):
        resp = httpx.get(f"{api_url}/api/v1/stations", timeout=5.0)
        assert resp.status_code == 200

        def _has_target_up() -> bool:
            r = httpx.get(f"{prom_url}/api/v1/query", params={"query": 'up{job="airq-api"}'}, timeout=5.0)
            r.raise_for_status()
            results = r.json()["data"]["result"]
            return any(item["value"][1] == "1" for item in results)

        wait_until(_has_target_up, timeout_s=120.0, interval_s=3.0, description="Prometheus up{job='airq-api'} == 1")

        def _has_requests_metric() -> bool:
            httpx.get(f"{api_url}/api/v1/readings/lp-west-01", timeout=5.0)
            r = httpx.get(
                f"{prom_url}/api/v1/query",
                params={"query": 'http_requests_total{job="airq-api",route="/api/v1/stations"}'},
                timeout=5.0,
            )
            r.raise_for_status()
            return len(r.json()["data"]["result"]) > 0

        wait_until(_has_requests_metric, timeout_s=90.0, interval_s=3.0, description="http_requests_total scraped")
