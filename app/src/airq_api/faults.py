"""Controlled fault-injection state for SLO alerting tests."""

from __future__ import annotations

import os
from dataclasses import dataclass

from pydantic import BaseModel, Field


class FaultConfig(BaseModel):
    """Payload for configuring fault injection on the admin endpoint."""

    error_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    latency_ms: int = Field(default=0, ge=0, le=10000)


@dataclass
class FaultState:
    """In-memory fault state shared between public and admin ASGI apps."""

    enabled: bool
    error_rate: float = 0.0
    latency_ms: int = 0

    @classmethod
    def from_env(cls) -> FaultState:
        raw = os.getenv("ENABLE_FAULT_INJECTION", "false").strip().lower()
        return cls(enabled=raw in {"1", "true", "yes"})

    def is_active(self) -> bool:
        return self.enabled and (self.error_rate > 0.0 or self.latency_ms > 0)

    def update(self, config: FaultConfig) -> None:
        self.error_rate = config.error_rate
        self.latency_ms = config.latency_ms

    def as_dict(self) -> dict[str, bool | float | int]:
        return {
            "enabled": self.enabled,
            "active": self.is_active(),
            "error_rate": self.error_rate,
            "latency_ms": self.latency_ms,
        }
