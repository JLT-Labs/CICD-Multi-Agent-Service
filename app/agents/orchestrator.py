from __future__ import annotations

from app.agents.builder import BuildAgent
from app.agents.deployer import DeployAgent
from app.agents.planner import PlannerAgent
from app.agents.tester import TestAgent
from app.schemas import AgentTrace, RunRequest, RunResult


class AgentOrchestrator:
    def __init__(
        self,
        planner: PlannerAgent | None = None,
        tester: TestAgent | None = None,
        builder: BuildAgent | None = None,
        deployer: DeployAgent | None = None,
    ) -> None:
        self.planner = planner or PlannerAgent()
        self.tester = tester or TestAgent()
        self.builder = builder or BuildAgent()
        self.deployer = deployer or DeployAgent()

    def run(self, payload: RunRequest) -> RunResult:
        run = RunResult(summary="Execution in progress.", traces=[])
        traces: list[AgentTrace] = []

        plan_trace = self.planner.run(payload)
        traces.append(plan_trace)

        test_trace = self.tester.run(payload)
        traces.append(test_trace)

        build_trace = self.builder.run(payload, run.run_id)
        traces.append(build_trace)

        deploy_trace = self.deployer.run(tests_ok=test_trace.success, build_ok=build_trace.success)
        traces.append(deploy_trace)

        status = "completed" if all(trace.success for trace in traces[:-1]) else "failed"
        summary = (
            f"Processed {payload.repository}@{payload.ref}. "
            f"Deploy recommendation: {'ready' if deploy_trace.success else 'not ready'}."
        )
        return RunResult(
            run_id=run.run_id,
            created_at_utc=run.created_at_utc,
            status=status,
            summary=summary,
            traces=traces,
        )
