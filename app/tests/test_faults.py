"""Tests for controlled fault injection on the admin port."""

from __future__ import annotations

from fastapi.testclient import TestClient

from airq_api.faults import FaultState
from airq_api.main import create_apps


def test_fault_injection_blocked_when_disabled() -> None:
    container = create_apps(faults=FaultState(enabled=False))
    admin = TestClient(container.admin_app)

    assert admin.get("/admin/fault").status_code == 403
    resp = admin.post("/admin/fault", json={"error_rate": 1.0, "latency_ms": 0})
    assert resp.status_code == 403


def test_fault_injection_triggers_500_and_recovers() -> None:
    container = create_apps(faults=FaultState(enabled=True))
    pub = TestClient(container.public_app)
    admin = TestClient(container.admin_app)

    enable_resp = admin.post("/admin/fault", json={"error_rate": 1.0, "latency_ms": 0})
    assert enable_resp.status_code == 200
    assert enable_resp.json()["active"] is True

    assert pub.get("/api/v1/stations").status_code == 500
    assert "airq_fault_injection_active 1.0" in admin.get("/metrics").text

    disable_resp = admin.post("/admin/fault", json={"error_rate": 0.0, "latency_ms": 0})
    assert disable_resp.status_code == 200
    assert disable_resp.json()["active"] is False
    assert pub.get("/api/v1/stations").status_code == 200
