from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass


@dataclass
class AzureDeployStatus:
    state: str
    details: dict[str, str]
    ok: bool


class AzureStatusService:
    def get_container_app_status(self) -> AzureDeployStatus:
        app_name = os.getenv("AZURE_CONTAINER_APP_NAME", "")
        resource_group = os.getenv("AZURE_RESOURCE_GROUP", "")
        cli_enabled = os.getenv("AZURE_CLI_ENABLED", "false").lower() == "true"

        if not app_name or not resource_group:
            return AzureDeployStatus(
                state="not_configured",
                details={
                    "hint": "Set AZURE_CONTAINER_APP_NAME and AZURE_RESOURCE_GROUP to enable live checks."
                },
                ok=False,
            )

        if not cli_enabled:
            return AzureDeployStatus(
                state="configured_cli_disabled",
                details={"app_name": app_name, "resource_group": resource_group},
                ok=False,
            )

        command = [
            "az",
            "containerapp",
            "show",
            "--name",
            app_name,
            "--resource-group",
            resource_group,
            "--output",
            "json",
        ]
        try:
            completed = subprocess.run(command, capture_output=True, text=True, timeout=40)
            if completed.returncode != 0:
                return AzureDeployStatus(
                    state="query_failed",
                    details={"stderr": completed.stderr.strip()},
                    ok=False,
                )

            payload = json.loads(completed.stdout)
            provisioning_state = payload.get("properties", {}).get("provisioningState", "unknown")
            running_status = payload.get("properties", {}).get("runningStatus", "unknown")
            is_ready = provisioning_state.lower() == "succeeded" and running_status.lower() in {
                "running",
                "ready",
            }
            return AzureDeployStatus(
                state="healthy" if is_ready else "unhealthy",
                details={
                    "app_name": app_name,
                    "resource_group": resource_group,
                    "provisioning_state": str(provisioning_state),
                    "running_status": str(running_status),
                },
                ok=is_ready,
            )
        except Exception as exc:  # noqa: BLE001
            return AzureDeployStatus(
                state="query_exception",
                details={"error": str(exc)},
                ok=False,
            )
