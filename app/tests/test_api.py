"""Unit tests for public API endpoints and readiness/liveness probes."""

from __future__ import annotations

import random

from fastapi.testclient import TestClient

from airq_api.faults import FaultState
from airq_api.health import ReadinessState
from airq_api.main import create_apps


def test_list_stations_and_get_reading() -> None:
    container = create_apps(
        faults=FaultState(enabled=False),
        rng=random.Random(42),
    )
    client = TestClient(container.public_app)

    stations_resp = client.get("/api/v1/stations")
    assert stations_resp.status_code == 200
    stations = stations_resp.json()["stations"]
    assert len(stations) == 2

    reading_resp = client.get("/api/v1/readings/lp-west-01")
    assert reading_resp.status_code == 200
    body = reading_resp.json()
    assert body["station_id"] == "lp-west-01"
    assert isinstance(body["co2_ppm"], float)
    assert isinstance(body["pm25_ug_m3"], float)


def test_unknown_station_returns_404() -> None:
    container = create_apps(faults=FaultState(enabled=False))
    client = TestClient(container.public_app)

    resp = client.get("/api/v1/readings/does-not-exist")
    assert resp.status_code == 404


def test_liveness_and_readiness_separation() -> None:
    readiness = ReadinessState(ready=True)
    container = create_apps(faults=FaultState(enabled=False), readiness=readiness)
    admin = TestClient(container.admin_app)

    assert admin.get("/healthz").status_code == 200
    assert admin.get("/readyz").status_code == 200

    readiness.mark_draining()
    assert admin.get("/healthz").status_code == 200
    assert admin.get("/readyz").status_code == 503
