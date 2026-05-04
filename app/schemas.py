from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field


AgentName = Literal["planner-agent", "test-agent", "build-agent", "deploy-agent"]


class RunRequest(BaseModel):
    repository: str = Field(..., description="Repository URL or name")
    ref: str = Field(default="main", description="Branch, tag, or commit")
    goal: str = Field(..., description="What should be validated/deployed")
    test_commands: list[str] = Field(default_factory=list)


class AgentTrace(BaseModel):
    agent: AgentName
    decision: str
    details: dict[str, Any] = Field(default_factory=dict)
    success: bool = True
    timestamp_utc: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class RunResult(BaseModel):
    run_id: str = Field(default_factory=lambda: str(uuid4()))
    created_at_utc: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    status: Literal["completed", "failed"] = "completed"
    summary: str
    traces: list[AgentTrace]
