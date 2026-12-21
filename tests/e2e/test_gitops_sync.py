"""Verify Argo CD Applications are Synced, Healthy, and tracking the PR commit SHA."""

from __future__ import annotations

import json
import subprocess

from conftest import expected_revision, wait_until

REQUIRED_APPS = ("gitops-root", "kube-prometheus-stack", "platform-alerts", "airq-api")


def _get_apps() -> dict[str, dict]:
    out = subprocess.check_output(
        ["kubectl", "-n", "argocd", "get", "applications.argoproj.io", "-o", "json"],
        text=True,
    )
    data = json.loads(out)
    return {item["metadata"]["name"]: item for item in data.get("items", [])}


def test_argocd_apps_synced_and_healthy() -> None:
    sha = expected_revision()

    def _all_ready() -> dict[str, dict] | None:
        apps = _get_apps()
        for name in REQUIRED_APPS:
            app = apps.get(name)
            if not app:
                return None
            status = app.get("status", {})
            if status.get("sync", {}).get("status") != "Synced":
                return None
            if status.get("health", {}).get("status") != "Healthy":
                return None
        return apps

    apps = wait_until(_all_ready, timeout_s=480.0, interval_s=5.0, description="Argo CD apps Synced+Healthy")
    if sha:
        assert apps["airq-api"]["status"]["sync"]["revision"] == sha
