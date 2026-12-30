from __future__ import annotations

import math

EARTH_RADIUS_KM = 6371.0

# Transport mode parameters: average urban speed (km/h), intercity speed (km/h), cost per km (€)
MODE_CONFIG: dict[str, dict] = {
    "walking": {"urban_kmh": 4.5, "intercity_kmh": 4.5, "eur_per_km": 0.0, "label": "Walking"},
    "bicycle": {"urban_kmh": 14.0, "intercity_kmh": 18.0, "eur_per_km": 0.02, "label": "Bicycle"},
    "motorcycle": {"urban_kmh": 28.0, "intercity_kmh": 78.0, "eur_per_km": 0.14, "label": "Motorcycle"},
    "car": {"urban_kmh": 24.0, "intercity_kmh": 92.0, "eur_per_km": 0.22, "label": "Car"},
    "train": {"urban_kmh": 26.0, "intercity_kmh": 145.0, "eur_per_km": 0.16, "label": "Train / Metro"},
    "flight": {"urban_kmh": 26.0, "intercity_kmh": 780.0, "eur_per_km": 0.13, "label": "Flight"},
    "mixed": {"urban_kmh": 12.0, "intercity_kmh": 135.0, "eur_per_km": 0.12, "label": "Walk + Rail / Air"},
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a)), 2)


def estimate_travel(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    mode: str = "mixed",
    intercity: bool = False,
) -> tuple[float, int, float]:
    """Return (distance_km, duration_minutes, cost_eur) between two points."""
    crow_km = haversine_km(lat1, lon1, lat2, lon2)
    # Approximate road/street detour factor
    road_km = round(crow_km * (1.28 if not intercity else 1.22), 2)
    cfg = MODE_CONFIG.get(mode, MODE_CONFIG["mixed"])

    # In mixed urban mode, use walking for short hops and metro/transit for longer hops
    effective_mode = mode
    if mode == "mixed" and not intercity:
        effective_mode = "walking" if road_km <= 1.8 else "train"
        cfg = MODE_CONFIG[effective_mode]

    speed = cfg["intercity_kmh"] if intercity else cfg["urban_kmh"]
    if intercity and effective_mode == "flight":
        buffer_min = 120
        road_km = round(crow_km, 1)
    else:
        buffer_min = 25 if intercity else (8 if effective_mode in ("train", "car") else 3)
    minutes = max(5 if not intercity else 45, int(round((road_km / speed) * 60)) + buffer_min)

    if intercity:
        if effective_mode == "flight":
            cost = round(max(65.0, 45.0 + road_km * cfg["eur_per_km"]), 2)
        else:
            cost = round(max(18.0, road_km * cfg["eur_per_km"]), 2)
    elif effective_mode == "train":
        cost = 2.15
    elif effective_mode == "car":
        cost = round(max(1.5, road_km * 0.25), 2)
    elif effective_mode == "motorcycle":
        cost = round(max(0.8, road_km * 0.14), 2)
    else:
        cost = 0.0

    return road_km, minutes, cost


def nearest_neighbor_2opt(items: list[dict]) -> list[dict]:
    """Order attractions using Nearest Neighbor followed by 2-opt refinement."""
    if len(items) <= 2:
        return list(items)

    # Start from the highest-scoring or westernmost attraction for natural flow
    remaining = list(items)
    ordered = [remaining.pop(0)]

    while remaining:
        last = ordered[-1]
        best_idx = min(
            range(len(remaining)),
            key=lambda i: haversine_km(last["lat"], last["lon"], remaining[i]["lat"], remaining[i]["lon"]),
        )
        ordered.append(remaining.pop(best_idx))

    # 2-opt refinement
    def path_dist(seq: list[dict]) -> float:
        return sum(
            haversine_km(seq[i]["lat"], seq[i]["lon"], seq[i + 1]["lat"], seq[i + 1]["lon"])
            for i in range(len(seq) - 1)
        )

    best = ordered
    best_d = path_dist(best)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best) - 1):
            for j in range(i + 1, len(best)):
                cand = best[:i] + best[i : j + 1][::-1] + best[j + 1 :]
                cand_d = path_dist(cand)
                if cand_d + 0.01 < best_d:
                    best = cand
                    best_d = cand_d
                    improved = True
    return best


def cluster_attractions_for_days(items: list[dict], num_days: int) -> list[list[dict]]:
    """Split attractions into geographic day clusters using simple k-means style partitioning."""
    if num_days <= 1 or len(items) <= 1:
        return [list(items)]

    # Initialize centroids evenly sorted by longitude
    sorted_items = sorted(items, key=lambda a: (a["lon"], a["lat"]))
    step = max(1, len(sorted_items) // num_days)
    centroids = [
        (sorted_items[min(i * step, len(sorted_items) - 1)]["lat"], sorted_items[min(i * step, len(sorted_items) - 1)]["lon"])
        for i in range(num_days)
    ]

    clusters: list[list[dict]] = [[] for _ in range(num_days)]
    for _ in range(6):
        clusters = [[] for _ in range(num_days)]
        for item in items:
            idx = min(
                range(num_days),
                key=lambda c: haversine_km(item["lat"], item["lon"], centroids[c][0], centroids[c][1]),
            )
            clusters[idx].append(item)
        new_centroids = []
        for c in range(num_days):
            if clusters[c]:
                avg_lat = sum(x["lat"] for x in clusters[c]) / len(clusters[c])
                avg_lon = sum(x["lon"] for x in clusters[c]) / len(clusters[c])
                new_centroids.append((avg_lat, avg_lon))
            else:
                new_centroids.append(centroids[c])
        centroids = new_centroids

    # Ensure non-empty days by borrowing from largest cluster if needed
    for c in range(num_days):
        if not clusters[c]:
            largest = max(range(num_days), key=lambda k: len(clusters[k]))
            if len(clusters[largest]) > 1:
                clusters[c].append(clusters[largest].pop())

    return clusters


def compare_transport_modes(
    origin_info: dict,
    dest_info: dict,
    distance_km: float | None = None,
    travellers: int = 1,
) -> list[dict]:
    crow = distance_km if distance_km is not None else haversine_km(
        origin_info["lat"], origin_info["lon"], dest_info["lat"], dest_info["lon"]
    )
    is_intercity = crow >= 25
    comparisons = []
    co2_map = {
        "walking": 0.0,
        "bicycle": 0.0,
        "train": 0.035,
        "motorcycle": 0.11,
        "car": 0.17,
        "flight": 0.21,
    }
    note_map = {
        "walking": "Best for short sightseeing hops under 2.5 km",
        "bicycle": "Great scenic pace; check elevation & weather",
        "train": "Fastest city-center to city-center with low emissions",
        "motorcycle": "Agile scenic roads; weather-sensitive",
        "car": "Flexible door-to-door; ideal for groups splitting fuel",
        "flight": "Best for long-distance & intercontinental journeys (>600 km)",
    }
    for mode in ("flight", "train", "car", "motorcycle", "bicycle", "walking"):
        dist, mins, unit_cost = estimate_travel(
            origin_info["lat"], origin_info["lon"], dest_info["lat"], dest_info["lon"], mode=mode, intercity=is_intercity
        )
        if distance_km is not None:
            dist = round(distance_km, 1)
            cfg = MODE_CONFIG[mode]
            speed = cfg["intercity_kmh"] if is_intercity else cfg["urban_kmh"]
            mins = max(5, int(round((dist / speed) * 60)) + (120 if mode == "flight" else (25 if is_intercity else 6)))
            unit_cost = round(max(65.0, 45.0 + dist * cfg["eur_per_km"]) if mode == "flight" else dist * cfg["eur_per_km"], 2)

        # Shared vehicle modes split cost across travellers
        group_cost = unit_cost if mode in ("car", "motorcycle") else unit_cost * travellers
        per_person = round(group_cost / max(1, travellers), 2)
        practical = True
        if mode == "walking" and dist > 20:
            practical = False
        if mode == "bicycle" and dist > 160:
            practical = False
        if mode == "flight" and dist < 180:
            practical = False
        if mode in ("car", "motorcycle", "train") and dist > 3200:
            practical = False

        comparisons.append(
            {
                "mode": mode,
                "label": MODE_CONFIG[mode]["label"],
                "distance_km": dist,
                "duration_minutes": mins,
                "duration_label": f"{mins // 60}h {mins % 60:02d}m" if mins >= 60 else f"{mins}m",
                "cost_per_person_eur": per_person,
                "group_cost_eur": round(group_cost, 2),
                "co2_kg_per_person": round(dist * co2_map[mode] / (travellers if mode == "car" else 1), 1),
                "practical": practical,
                "note": note_map[mode],
            }
        )
    return comparisons
