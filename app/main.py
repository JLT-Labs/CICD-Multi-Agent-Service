from __future__ import annotations

from fastapi import FastAPI, HTTPException

from app.schemas import RunRequest, RunResult
from app.services.run_store import InMemoryRunStore

app = FastAPI(title="CI/CD Multi-Agent Service", version="0.1.0")
store = InMemoryRunStore()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/runs", response_model=list[RunResult])
def list_runs() -> list[RunResult]:
    return store.list_all()


@app.get("/runs/{run_id}", response_model=RunResult)
def get_run(run_id: str) -> RunResult:
    run = store.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@app.post("/runs", response_model=RunResult, status_code=201)
def create_run(payload: RunRequest) -> RunResult:
    summary = (
        f"Received request for {payload.repository}@{payload.ref}."
        " Multi-agent execution is not wired yet."
    )
    run = RunResult(summary=summary, traces=[])
    store.save(run)
    return run
