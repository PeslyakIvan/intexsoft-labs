from pathlib import Path

import yaml
from fastapi.testclient import TestClient
from openapi_spec_validator import validate

from src.main import app, reset_state


BASE_DIR = Path(__file__).resolve().parents[1]
README_PATH = BASE_DIR / "README.md"
USER_DOC_PATH = BASE_DIR / "docs" / "user.md"
TECH_DOC_PATH = BASE_DIR / "docs" / "tech.md"
OPENAPI_PATH = BASE_DIR / "openapi.yaml"
MAIN_PATH = BASE_DIR / "src" / "main.py"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_openapi() -> dict:
    with OPENAPI_PATH.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def test_required_files_exist():
    assert README_PATH.exists()
    assert USER_DOC_PATH.exists()
    assert TECH_DOC_PATH.exists()
    assert OPENAPI_PATH.exists()
    assert MAIN_PATH.exists()
    assert (BASE_DIR / "tests" / "test_lab8.py").exists()


def test_readme_has_required_content():
    content = read_text(README_PATH)
    assert "# Задача 22: Мониторинг серверов (алерты)" in content
    assert "**Студент:** Песляк И. В.**" not in content
    assert "**Студент:** Песляк И. В.**" not in content
    assert "**Студент:** Песляк И. В." in content
    assert "Приём метрик и список алертов (учебно). User: что делать при алерте. Tech: пороги, формат метрики. OpenAPI: push метрики, список алертов, acknowledge алерта, health узлов." in content
    assert "docs/user.md" in content
    assert "docs/tech.md" in content
    assert "openapi.yaml" in content
    assert "src/main.py" in content


def test_openapi_is_valid_and_has_required_operations():
    spec = load_openapi()
    validate(spec)
    assert spec["openapi"].startswith("3.")
    assert "info" in spec
    assert "paths" in spec
    assert "components" in spec
    assert "schemas" in spec["components"]
    paths = spec["paths"]
    assert "post" in paths["/metrics"]
    assert "get" in paths["/alerts"]
    assert "post" in paths["/alerts/{alert_id}/acknowledge"]
    assert "get" in paths["/nodes/health"]
    assert "get" in paths["/health"]
    operation_count = 0
    for path_item in paths.values():
        for method in path_item:
            if method.lower() in {"get", "post", "put", "patch", "delete"}:
                operation_count += 1
    assert operation_count >= 5


def test_docs_have_domain_terms():
    user_doc = read_text(USER_DOC_PATH)
    tech_doc = read_text(TECH_DOC_PATH)
    for term in ["алерт", "метрик", "узл", "active", "acknowledged"]:
        assert term.lower() in user_doc.lower()
        assert term.lower() in tech_doc.lower()


def test_health_endpoint():
    reset_state()
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_push_metric_creates_alert_and_updates_existing_active_alert():
    reset_state()
    client = TestClient(app)
    payload = {
        "node_id": "server-01",
        "metric_type": "cpu",
        "value": 91.5,
        "timestamp": "2026-05-20T10:00:00Z",
    }
    response = client.post("/metrics", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["alert_created"] is True
    assert body["alert"]["status"] == "active"
    assert body["alert"]["threshold"] == 85.0

    payload["value"] = 95.0
    second = client.post("/metrics", json=payload)
    assert second.status_code == 201
    second_body = second.json()
    assert second_body["alert_created"] is False
    assert second_body["alert"]["id"] == body["alert"]["id"]
    assert second_body["alert"]["value"] == 95.0


def test_list_alerts_with_filter():
    reset_state()
    client = TestClient(app)
    client.post(
        "/metrics",
        json={
            "node_id": "server-01",
            "metric_type": "cpu",
            "value": 92.0,
        },
    )
    client.post(
        "/metrics",
        json={
            "node_id": "server-02",
            "metric_type": "ram",
            "value": 70.0,
        },
    )
    response = client.get("/alerts")
    assert response.status_code == 200
    assert len(response.json()) == 1

    active = client.get("/alerts", params={"status": "active"})
    assert active.status_code == 200
    assert len(active.json()) == 1
    assert active.json()[0]["status"] == "active"

    acknowledged = client.get("/alerts", params={"status": "acknowledged"})
    assert acknowledged.status_code == 200
    assert acknowledged.json() == []


def test_acknowledge_alert():
    reset_state()
    client = TestClient(app)
    created = client.post(
        "/metrics",
        json={
            "node_id": "server-01",
            "metric_type": "disk",
            "value": 97.0,
        },
    )
    alert_id = created.json()["alert"]["id"]

    response = client.post(f"/alerts/{alert_id}/acknowledge")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "acknowledged"
    assert body["acknowledged_at"] is not None

    second = client.post(f"/alerts/{alert_id}/acknowledge")
    assert second.status_code == 409


def test_acknowledge_missing_alert_returns_404():
    reset_state()
    client = TestClient(app)
    response = client.post("/alerts/999/acknowledge")
    assert response.status_code == 404


def test_nodes_health_reflects_metrics_and_alerts():
    reset_state()
    client = TestClient(app)
    client.post(
        "/metrics",
        json={
            "node_id": "server-02",
            "metric_type": "ram",
            "value": 93.0,
        },
    )
    client.post(
        "/metrics",
        json={
            "node_id": "server-01",
            "metric_type": "cpu",
            "value": 50.0,
        },
    )

    response = client.get("/nodes/health")
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 2
    statuses = {node["node_id"]: node["status"] for node in body["nodes"]}
    assert statuses["server-02"] == "critical"
    assert statuses["server-01"] == "ok"
