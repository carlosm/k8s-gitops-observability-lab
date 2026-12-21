"""Helpers and port-forward fixtures for end-to-end kind + Argo CD tests."""

from __future__ import annotations

import os
import subprocess
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from typing import TypeVar

import httpx

T = TypeVar("T")


def wait_until(
    fn: Callable[[], T | None],
    *,
    timeout_s: float = 300.0,
    interval_s: float = 3.0,
    description: str = "condition",
) -> T:
    deadline = time.monotonic() + timeout_s
    last_exc: Exception | None = None
    while time.monotonic() < deadline:
        try:
            result = fn()
            if result is not None and result is not False:
                return result
        except Exception as exc:
            last_exc = exc
        time.sleep(interval_s)
    msg = f"Timed out after {timeout_s}s waiting for {description}"
    if last_exc is not None:
        msg += f" (last error: {last_exc})"
    raise TimeoutError(msg)


@contextmanager
def port_forward(namespace: str, resource: str, local_port: int, remote_port: int) -> Generator[str, None, None]:
    proc = subprocess.Popen(
        ["kubectl", "-n", namespace, "port-forward", resource, f"{local_port}:{remote_port}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    base_url = f"http://127.0.0.1:{local_port}"
    try:
        def _ready() -> bool:
            if proc.poll() is not None:
                err = proc.stderr.read() if proc.stderr else ""
                raise RuntimeError(f"port-forward exited early: {err}")
            try:
                httpx.get(base_url, timeout=1.0)
                return True
            except httpx.ConnectError:
                return False

        wait_until(_ready, timeout_s=30.0, interval_s=0.5, description=f"port-forward {resource}")
        yield base_url
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def expected_revision() -> str | None:
    return os.getenv("EXPECTED_SHA")
