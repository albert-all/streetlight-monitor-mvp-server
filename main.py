from fastapi import FastAPI, Query
from typing import List
from db import init_db, get_conn
from models import EventIn, UploadResponse, IncidentsResponse, IncidentOut
from services import cluster_events_dbscan

app = FastAPI(title="StreetLight Monitor API", version="0.1")


@app.on_event("startup")
def _startup():
    init_db()


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/events", response_model=UploadResponse)
def post_events(events: List[EventIn]):
    if not events:
        return {"stored": 0}

    rows = [
        (e.created_at_ms, e.lat, e.lon, e.probability, e.frame_id)
        for e in events
    ]

    conn = get_conn()
    try:
        conn.executemany(
            "INSERT INTO events (created_at_ms, lat, lon, probability, frame_id) VALUES (?, ?, ?, ?, ?)",
            rows,
        )
        conn.commit()
        return {"stored": len(rows)}
    finally:
        conn.close()


@app.get("/incidents", response_model=IncidentsResponse)
def get_incidents(
    eps_m: float = Query(40.0, ge=1.0, description="DBSCAN eps in meters"),
    min_samples: int = Query(3, ge=1, description="DBSCAN min_samples"),
    prob_threshold: float = Query(0.85, ge=0.0, le=1.0, description="Use only events with probability >= threshold"),
):
    conn = get_conn()
    try:
        cur = conn.execute(
            "SELECT created_at_ms, lat, lon, probability, frame_id FROM events WHERE probability >= ?",
            (prob_threshold,),
        )
        events = [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()

    result = cluster_events_dbscan(events, eps_m=eps_m, min_samples=min_samples)

    incidents = [IncidentOut(**inc) for inc in result["incidents"]]

    return {
        "eps_m": eps_m,
        "min_samples": min_samples,
        "points_total": len(events),
        "points_used": len(events),
        "incidents": incidents,
        "noise_points": result["noise_points"],
    }