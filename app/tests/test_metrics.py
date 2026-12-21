"""Tests for RED metrics and low-cardinality route labels."""

from __future__ import annotations

from fastapi.testclient import TestClient

from airq_api.faults import FaultState
from airq_api.main import create_apps


def test_unmatched_routes_collapse_to_unmatched_label() -> None:
    container = create_apps(faults=FaultState(enabled=False))
    pub = TestClient(container.public_app)
    admin = TestClient(container.admin_app)

    assert pub.get("/wp-login.php").status_code == 404
    assert pub.get("/random/arbitrary/path/12345").status_code == 404
    assert pub.get("/api/v1/readings/lp-west-01").status_code == 200

    metrics_text = admin.get("/metrics").text
    assert 'route="unmatched",status_code="404"} 2.0' in metrics_text
    assert "/wp-login.php" not in metrics_text
    assert "/random/arbitrary/path/12345" not in metrics_text
    assert 'route="/api/v1/readings/{station_id}",status_code="200"} 1.0' in metrics_text
    assert 'le="0.3"' in metrics_text
