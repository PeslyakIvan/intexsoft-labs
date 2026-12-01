from datetime import datetime, timezone
from enum import Enum

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(
    title="Server Monitoring Alerts API",
    version="1.0.0",
    description="Учебный stub-сервис для приёма метрик, создания алертов и проверки состояния узлов.",
)

THRESHOLDS = {
    "cpu": 85.0,
    "ram": 90.0,
    "disk": 95.0,
}

metrics_store = []
alerts_store = []
nodes_store = {}
alert_counter = 1


class MetricType(str, Enum):
    cpu = "cpu"
    ram = "ram"
    disk = "disk"


class AlertStatus(str, Enum):
    active = "active"
    acknowledged = "acknowledged"


class MetricIn(BaseModel):
    node_id: str = Field(min_length=1)
    metric_type: MetricType
    value: float = Field(ge=0, le=100)
    timestamp: datetime | None = None


class Alert(BaseModel):
    id: int
    node_id: str
    metric_type: MetricType
    value: float
    threshold: float
    status: AlertStatus
    created_at: datetime
    acknowledged_at: datetime | None = None


class MetricAccepted(BaseModel):
    node_id: str
    metric_type: MetricType
    value: float
    threshold: float
    timestamp: datetime
    alert_created: bool
    alert: Alert | None = None


class NodeHealth(BaseModel):
    node_id: str
    status: str
    last_metrics: dict[str, float]
    active_alerts: int
    last_seen: datetime | None = None


class NodesHealthResponse(BaseModel):
    nodes: list[NodeHealth]
    count: int


class HealthResponse(BaseModel):
    status: str


class ErrorResponse(BaseModel):
    detail: str


def reset_state():
    global alert_counter
    metrics_store.clear()
    alerts_store.clear()
    nodes_store.clear()
    alert_counter = 1


def get_now():
    return datetime.now(timezone.utc)


def find_active_alert(node_id: str, metric_type: str):
    for alert in alerts_store:
        if (
            alert["node_id"] == node_id
            and alert["metric_type"] == metric_type
            and alert["status"] == AlertStatus.active.value
        ):
            return alert
    return None


def build_node_health(node_id: str, data: dict):
    active_alerts = 0
    for alert in alerts_store:
        if alert["node_id"] == node_id and alert["status"] == AlertStatus.active.value:
            active_alerts += 1
    status = "ok"
    if active_alerts > 0:
        status = "critical"
    return {
        "node_id": node_id,
        "status": status,
        "last_metrics": data["last_metrics"],
        "active_alerts": active_alerts,
        "last_seen": data["last_seen"],
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health():
    return {"status": "ok"}


@app.post(
    "/metrics",
    response_model=MetricAccepted,
    tags=["Metrics"],
    status_code=201,
)
def push_metric(metric: MetricIn):
    global alert_counter
    timestamp = metric.timestamp or get_now()
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    metric_type = metric.metric_type.value
    threshold = THRESHOLDS[metric_type]
    record = {
        "node_id": metric.node_id,
        "metric_type": metric_type,
        "value": metric.value,
        "timestamp": timestamp,
    }
    metrics_store.append(record)

    node_data = nodes_store.get(metric.node_id)
    if node_data is None:
        node_data = {"last_metrics": {}, "last_seen": timestamp}
        nodes_store[metric.node_id] = node_data
    node_data["last_metrics"][metric_type] = metric.value
    node_data["last_seen"] = timestamp

    alert_created = False
    alert_payload = None
    if metric.value > threshold:
        existing = find_active_alert(metric.node_id, metric_type)
        if existing is None:
            alert_payload = {
                "id": alert_counter,
                "node_id": metric.node_id,
                "metric_type": metric_type,
                "value": metric.value,
                "threshold": threshold,
                "status": AlertStatus.active.value,
                "created_at": timestamp,
                "acknowledged_at": None,
            }
            alerts_store.append(alert_payload)
            alert_counter += 1
            alert_created = True
        else:
            existing["value"] = metric.value
            existing["created_at"] = timestamp
            alert_payload = existing

    return {
        "node_id": metric.node_id,
        "metric_type": metric_type,
        "value": metric.value,
        "threshold": threshold,
        "timestamp": timestamp,
        "alert_created": alert_created,
        "alert": alert_payload,
    }


@app.get("/alerts", response_model=list[Alert], tags=["Alerts"])
def list_alerts(status: AlertStatus | None = Query(default=None)):
    if status is None:
        return alerts_store
    result = []
    for alert in alerts_store:
        if alert["status"] == status.value:
            result.append(alert)
    return result


@app.post(
    "/alerts/{alert_id}/acknowledge",
    response_model=Alert,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
    tags=["Alerts"],
)
def acknowledge_alert(alert_id: int):
    for alert in alerts_store:
        if alert["id"] == alert_id:
            if alert["status"] == AlertStatus.acknowledged.value:
                raise HTTPException(status_code=409, detail="Alert already acknowledged")
            alert["status"] = AlertStatus.acknowledged.value
            alert["acknowledged_at"] = get_now()
            return alert
    raise HTTPException(status_code=404, detail="Alert not found")


@app.get("/nodes/health", response_model=NodesHealthResponse, tags=["Nodes"])
def nodes_health():
    nodes = []
    for node_id, data in nodes_store.items():
        nodes.append(build_node_health(node_id, data))
    nodes.sort(key=lambda item: item["node_id"])
    return {"nodes": nodes, "count": len(nodes)}
