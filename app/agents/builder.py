from __future__ import annotations

from datetime import datetime, timezone

from app.schemas import AgentTrace, RunRequest


class BuildAgent:
    def run(self, payload: RunRequest, run_id: str) -> AgentTrace:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        ref_slug = payload.ref.replace("/", "-")
        image_tag = f"{ref_slug}-{run_id[:8]}-{stamp}"
        image_name = "cicd-multi-agent-service"
        return AgentTrace(
            agent="build-agent",
            decision="Build metadata prepared for container image.",
            details={
                "image_name": image_name,
                "image_tag": image_tag,
                "full_image_ref": f"{image_name}:{image_tag}",
            },
            success=True,
        )
