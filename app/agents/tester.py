from __future__ import annotations

from app.schemas import AgentTrace, RunRequest
from app.services.command_runner import CommandRunner


class TestAgent:
    def __init__(self, command_runner: CommandRunner | None = None) -> None:
        self.command_runner = command_runner or CommandRunner()

    def run(self, payload: RunRequest) -> AgentTrace:
        commands = payload.test_commands or ["python -m pytest -q"]
        results = []
        all_passed = True

        for command in commands:
            result = self.command_runner.run(command)
            results.append(
                {
                    "command": result.command,
                    "exit_code": result.exit_code,
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "timed_out": result.timed_out,
                }
            )
            if result.exit_code != 0:
                all_passed = False

        decision = "All validation commands passed." if all_passed else "Validation failed; block deploy."
        return AgentTrace(
            agent="test-agent",
            decision=decision,
            details={"results": results},
            success=all_passed,
        )
