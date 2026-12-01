import os

import redis
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Metrics Monitoring API")

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
DEFAULT_TTL = int(os.getenv("METRICS_TTL", 3600))

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


class MetricIn(BaseModel):
    key: str
    value: float
    ttl: int | None = None


@app.get("/health")
def health():
    try:
        r.ping()
        return {"status": "ok"}
    except redis.RedisError:
        raise HTTPException(status_code=503, detail="Redis unavailable")


@app.post("/metrics")
def push_metric(metric: MetricIn):
    expire_seconds = metric.ttl if metric.ttl is not None else DEFAULT_TTL
    if expire_seconds > 0:
        r.setex(metric.key, expire_seconds, metric.value)
    else:
        r.set(metric.key, metric.value)
    return {"key": metric.key, "value": metric.value, "ttl": expire_seconds}


@app.get("/metrics")
def list_keys():
    keys = r.keys("*")
    return {"keys": keys, "count": len(keys)}


@app.get("/metrics/{key}")
def get_metric(key: str):
    val = r.get(key)
    if val is None:
        raise HTTPException(status_code=404, detail="Metric not found")
    ttl = r.ttl(key)
    return {"key": key, "value": float(val), "ttl": ttl}
