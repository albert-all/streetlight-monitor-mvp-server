from typing import List, Dict, Any, Tuple
import numpy as np
from sklearn.cluster import DBSCAN

# Простой перевод lat/lon -> метры (локальная аппроксимация вокруг средней широты)
def latlon_to_xy_m(lat: np.ndarray, lon: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    # Средняя широта для масштаба по долготе
    lat0 = np.mean(lat) * np.pi / 180.0
    m_per_deg_lat = 111_320.0
    m_per_deg_lon = 111_320.0 * np.cos(lat0)

    x = lon * m_per_deg_lon
    y = lat * m_per_deg_lat
    return x, y


def cluster_events_dbscan(
    events: List[Dict[str, Any]],
    eps_m: float,
    min_samples: int,
) -> Dict[str, Any]:
    if not events:
        return {
            "labels": np.array([], dtype=int),
            "incidents": [],
            "noise_points": 0,
        }

    lat = np.array([e["lat"] for e in events], dtype=float)
    lon = np.array([e["lon"] for e in events], dtype=float)
    created = np.array([e["created_at_ms"] for e in events], dtype=np.int64)
    prob = np.array([e["probability"] for e in events], dtype=float)

    x, y = latlon_to_xy_m(lat, lon)
    X = np.column_stack([x, y])

    model = DBSCAN(eps=eps_m, min_samples=min_samples)
    labels = model.fit_predict(X)

    incidents = []
    noise_points = int(np.sum(labels == -1))

    cluster_ids = sorted(set(labels.tolist()) - {-1})
    for cid in cluster_ids:
        idx = np.where(labels == cid)[0]
        center_lat = float(np.mean(lat[idx]))
        center_lon = float(np.mean(lon[idx]))
        incidents.append(
            {
                "incident_id": int(cid),
                "count": int(len(idx)),
                "center_lat": center_lat,
                "center_lon": center_lon,
                "first_time_ms": int(np.min(created[idx])),
                "last_time_ms": int(np.max(created[idx])),
                "max_probability": float(np.max(prob[idx])),
            }
        )

    return {
        "labels": labels,
        "incidents": incidents,
        "noise_points": noise_points,
    }