"""Liveness and readiness state management."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ReadinessState:
    """Tracks whether the instance should receive public traffic."""

    ready: bool = True

    def mark_ready(self) -> None:
        self.ready = True

    def mark_draining(self) -> None:
        self.ready = False
