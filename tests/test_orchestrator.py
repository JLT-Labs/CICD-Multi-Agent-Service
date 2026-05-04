from app.agents.orchestrator import AgentOrchestrator
from app.schemas import RunRequest
from app.services.azure_status import AzureDeployStatus, AzureStatusService
from app.services.command_runner import CommandResult, CommandRunner


class FakeCommandRunner(CommandRunner):
    def __init__(self, exit_code: int) -> None:
        super().__init__()
        self._exit_code = exit_code

    def run(self, command: str) -> CommandResult:  # noqa: ARG002
        return CommandResult(command=command, exit_code=self._exit_code, stdout="", stderr="")


class FakeAzureStatus(AzureStatusService):
    def __init__(self, ok: bool) -> None:
        self._ok = ok

    def get_container_app_status(self) -> AzureDeployStatus:
        return AzureDeployStatus(
            state="healthy" if self._ok else "unhealthy",
            details={},
            ok=self._ok,
        )


def test_orchestrator_ready_to_deploy_when_checks_pass() -> None:
    from app.agents.builder import BuildAgent
    from app.agents.deployer import DeployAgent
    from app.agents.planner import PlannerAgent
    from app.agents.tester import TestAgent

    orchestrator = AgentOrchestrator(
        planner=PlannerAgent(),
        tester=TestAgent(command_runner=FakeCommandRunner(exit_code=0)),
        builder=BuildAgent(),
        deployer=DeployAgent(azure_status=FakeAzureStatus(ok=True)),
    )
    payload = RunRequest(repository="org/repo", ref="main", goal="deploy", test_commands=["echo ok"])

    run = orchestrator.run(payload)
    assert run.status == "completed"
    assert run.traces[-1].details["ready_to_deploy"] is True


def test_orchestrator_not_ready_when_test_fails() -> None:
    from app.agents.builder import BuildAgent
    from app.agents.deployer import DeployAgent
    from app.agents.planner import PlannerAgent
    from app.agents.tester import TestAgent

    orchestrator = AgentOrchestrator(
        planner=PlannerAgent(),
        tester=TestAgent(command_runner=FakeCommandRunner(exit_code=1)),
        builder=BuildAgent(),
        deployer=DeployAgent(azure_status=FakeAzureStatus(ok=True)),
    )
    payload = RunRequest(repository="org/repo", ref="main", goal="deploy", test_commands=["echo fail"])

    run = orchestrator.run(payload)
    assert run.status == "failed"
    assert run.traces[-1].details["ready_to_deploy"] is False
