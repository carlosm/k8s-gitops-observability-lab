"""FastAPI entrypoints splitting public API (:8080) and admin/metrics (:8081)."""

from __future__ import annotations

import asyncio
import os
import random
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime

import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse, PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST

from airq_api.faults import FaultConfig, FaultState
from airq_api.health import ReadinessState
from airq_api.metrics import AppMetrics

STATIONS: dict[str, dict[str, str | float]] = {
    "lp-west-01": {
        "name": "La Palma West Coastal",
        "baseline_co2_ppm": 425.0,
        "baseline_pm25": 6.2,
    },
    "lp-valley-02": {
        "name": "Aridane Valley",
        "baseline_co2_ppm": 438.0,
        "baseline_pm25": 8.1,
    },
}


@dataclass
class AppContainer:
    """Holds both ASGI apps and their shared runtime state."""

    public_app: FastAPI
    admin_app: FastAPI
    metrics: AppMetrics
    faults: FaultState
    readiness: ReadinessState


def _resolve_route_label(request: Request) -> str:
    # Unmatched paths (404 scans/probes) collapse to "unmatched" to protect Prometheus cardinality.
    route = request.scope.get("route")
    path = getattr(route, "path", None)
    return path if isinstance(path, str) else "unmatched"


def create_apps(
    faults: FaultState | None = None,
    readiness: ReadinessState | None = None,
    metrics: AppMetrics | None = None,
    rng: random.Random | None = None,
) -> AppContainer:
    fault_state = faults or FaultState.from_env()
    ready_state = readiness or ReadinessState(ready=True)
    app_metrics = metrics or AppMetrics.create()
    rand = rng or random.Random()

    app_metrics.fault_injection_active.set(1.0 if fault_state.is_active() else 0.0)

    public_app = FastAPI(title="airq-api", version="0.1.0")
    admin_app = FastAPI(title="airq-api-admin", version="0.1.0", docs_url=None, redoc_url=None)

    @public_app.middleware("http")
    async def red_metrics_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        start = time.perf_counter()
        status_code = 500
        try:
            if fault_state.enabled and fault_state.latency_ms > 0:
                await asyncio.sleep(fault_state.latency_ms / 1000.0)
            should_fail = (
                fault_state.enabled
                and fault_state.error_rate > 0.0
                and (fault_state.error_rate >= 1.0 or rand.random() < fault_state.error_rate)
            )
            if should_fail:
                    response: Response = JSONResponse(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        content={"detail": "Injected fault"},
                    )
                    status_code = response.status_code
                    return response
            response = await call_next(request)
            status_code = response.status_code
            return response
        finally:
            elapsed = time.perf_counter() - start
            route_label = _resolve_route_label(request)
            app_metrics.observe_request(request.method, route_label, status_code, elapsed)

    @public_app.get("/api/v1/stations")
    async def list_stations() -> dict[str, list[dict[str, str | float]]]:
        return {
            "stations": [
                {"id": station_id, **meta} for station_id, meta in STATIONS.items()
            ]
        }

    @public_app.get("/api/v1/readings/{station_id}")
    async def get_reading(station_id: str) -> dict[str, str | float]:
        station = STATIONS.get(station_id)
        if station is None:
            raise HTTPException(status_code=404, detail="Station not found")
        co2 = float(station["baseline_co2_ppm"]) + round(rand.uniform(-4.0, 4.0), 1)
        pm25 = float(station["baseline_pm25"]) + round(rand.uniform(-0.8, 0.8), 2)
        return {
            "station_id": station_id,
            "station_name": str(station["name"]),
            "co2_ppm": co2,
            "pm25_ug_m3": pm25,
            "observed_at": datetime.now(UTC).isoformat(),
        }

    @admin_app.get("/healthz")
    async def liveness() -> dict[str, str]:
        # Liveness intentionally avoids downstream checks to prevent cascading restarts.
        return {"status": "alive"}

    @admin_app.get("/readyz")
    async def readiness_probe() -> JSONResponse:
        if not ready_state.ready:
            return JSONResponse(status_code=503, content={"status": "draining"})
        return JSONResponse(status_code=200, content={"status": "ready"})

    @admin_app.get("/metrics")
    async def prometheus_metrics() -> Response:
        return PlainTextResponse(content=app_metrics.render(), media_type=CONTENT_TYPE_LATEST)

    @admin_app.get("/admin/fault")
    async def get_fault_state() -> dict[str, bool | float | int]:
        if not fault_state.enabled:
            raise HTTPException(status_code=403, detail="Fault injection is disabled")
        return fault_state.as_dict()

    @admin_app.post("/admin/fault")
    async def set_fault_state(config: FaultConfig) -> dict[str, bool | float | int]:
        if not fault_state.enabled:
            raise HTTPException(status_code=403, detail="Fault injection is disabled")
        fault_state.update(config)
        app_metrics.fault_injection_active.set(1.0 if fault_state.is_active() else 0.0)
        return fault_state.as_dict()

    return AppContainer(
        public_app=public_app,
        admin_app=admin_app,
        metrics=app_metrics,
        faults=fault_state,
        readiness=ready_state,
    )


async def serve() -> None:
    container = create_apps()
    public_port = int(os.getenv("PUBLIC_PORT", "8080"))
    admin_port = int(os.getenv("ADMIN_PORT", "8081"))

    public_server = uvicorn.Server(
        uvicorn.Config(container.public_app, host="0.0.0.0", port=public_port, log_level="info")
    )
    admin_server = uvicorn.Server(
        uvicorn.Config(container.admin_app, host="0.0.0.0", port=admin_port, log_level="warning")
    )

    try:
        await asyncio.gather(public_server.serve(), admin_server.serve())
    finally:
        container.readiness.mark_draining()


def main() -> None:
    asyncio.run(serve())


if __name__ == "__main__":
    main()
