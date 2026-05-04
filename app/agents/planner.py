from __future__ import annotations

from app.schemas import AgentTrace, RunRequest
from app.services.llm_adapter import OptionalLLMAdapter


class PlannerAgent:
    def __init__(self, llm: OptionalLLMAdapter | None = None) -> None:
        self.llm = llm or OptionalLLMAdapter()

    def run(self, payload: RunRequest) -> AgentTrace:
        llm_summary = self.llm.summarize(
            f"Create a concise CI/CD plan for repo={payload.repository}, ref={payload.ref}, goal={payload.goal}"
        )
        plan = [
            "Validate repository metadata",
            "Run configured test commands",
            "Build deployment image metadata",
            "Check Azure deploy readiness",
        ]
        return AgentTrace(
            agent="planner-agent",
            decision="Plan generated for multi-agent CI/CD flow.",
            details={
                "plan_steps": plan,
                "llm_summary": llm_summary,
                "long_chain_reasoning": True,
                "multi_agent_collaboration": True,
            },
            success=True,
        )
