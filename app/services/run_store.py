from __future__ import annotations

from typing import Dict, List

from app.schemas import RunResult


class InMemoryRunStore:
    def __init__(self) -> None:
        self._runs: Dict[str, RunResult] = {}

    def save(self, run: RunResult) -> None:
        self._runs[run.run_id] = run

    def get(self, run_id: str) -> RunResult | None:
        return self._runs.get(run_id)

    def list_all(self) -> List[RunResult]:
        return sorted(self._runs.values(), key=lambda r: r.created_at_utc, reverse=True)
