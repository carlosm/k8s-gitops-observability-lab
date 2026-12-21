"""End-to-end SLO burn-rate alerting test: inject faults -> Prometheus firing -> Alertmanager."""

from __future__ import annotations

import httpx

from conftest import port_forward, wait_until


def test_fault_injection_triggers_fast_burn_alert_in_alertmanager() -> None:
    with (
        port_forward("apps", "svc/airq-api", 18082, 8080) as api_url,
        port_forward("apps", "svc/airq-api-metrics", 18083, 8081) as admin_url,
        port_forward("monitoring", "svc/kube-prometheus-stack-prometheus", 19091, 9090) as prom_url,
        port_forward("monitoring", "svc/kube-prometheus-stack-alertmanager", 19093, 9093) as am_url,
    ):
        # 1. Seed initial healthy samples
        for _ in range(5):
            assert httpx.get(f"{api_url}/api/v1/stations", timeout=5.0).status_code == 200

        # 2. Enable 100% fault injection via admin port (:8081)
        fault_resp = httpx.post(f"{admin_url}/admin/fault", json={"error_rate": 1.0, "latency_ms": 0}, timeout=5.0)
        assert fault_resp.status_code == 200

        try:
            def _prom_alert_firing() -> bool:
                # Generate failing traffic continuously so rate() windows observe 100% 5xx
                for _ in range(3):
                    httpx.get(f"{api_url}/api/v1/stations", timeout=5.0)
                r = httpx.get(f"{prom_url}/api/v1/alerts", timeout=5.0)
                r.raise_for_status()
                alerts = r.json()["data"]["alerts"]
                return any(
                    a["labels"].get("alertname") == "AirqApiErrorBudgetFastBurn" and a.get("state") == "firing"
                    for a in alerts
                )

            wait_until(
                _prom_alert_firing,
                timeout_s=360.0,
                interval_s=5.0,
                description="AirqApiErrorBudgetFastBurn firing in Prometheus",
            )

            def _alert_in_alertmanager() -> bool:
                r = httpx.get(f"{am_url}/api/v2/alerts", timeout=5.0)
                r.raise_for_status()
                return any(a.get("labels", {}).get("alertname") == "AirqApiErrorBudgetFastBurn" for a in r.json())

            wait_until(
                _alert_in_alertmanager,
                timeout_s=90.0,
                interval_s=3.0,
                description="AirqApiErrorBudgetFastBurn received by Alertmanager",
            )
        finally:
            httpx.post(f"{admin_url}/admin/fault", json={"error_rate": 0.0, "latency_ms": 0}, timeout=5.0)
