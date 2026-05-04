from __future__ import annotations

from app.schemas import AgentTrace
from app.services.azure_status import AzureStatusService


class DeployAgent:
    def __init__(self, azure_status: AzureStatusService | None = None) -> None:
        self.azure_status = azure_status or AzureStatusService()

    def run(self, tests_ok: bool, build_ok: bool) -> AgentTrace:
        status = self.azure_status.get_container_app_status()
        ready = tests_ok and build_ok and status.ok

        if not tests_ok or not build_ok:
            decision = "Deployment blocked due to failed upstream validation."
        elif status.ok:
            decision = "Deployment target is healthy and ready."
        else:
            decision = "Deployment target is not confirmed healthy; require manual verification."

        return AgentTrace(
            agent="deploy-agent",
            decision=decision,
            details={
                "azure_state": status.state,
                "azure_details": status.details,
                "ready_to_deploy": ready,
            },
            success=ready,
        )
