from fastapi.testclient import TestClient

from app.main import app


def test_create_run_and_read_back() -> None:
    client = TestClient(app)

    create_response = client.post(
        "/runs",
        json={
            "repository": "org/repo",
            "ref": "main",
            "goal": "Validate CI then deploy if safe",
            "test_commands": ["pytest -q"],
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["status"] == "completed"
    assert created["traces"] == []

    run_id = created["run_id"]
    get_response = client.get(f"/runs/{run_id}")
    assert get_response.status_code == 200
    assert get_response.json()["run_id"] == run_id
