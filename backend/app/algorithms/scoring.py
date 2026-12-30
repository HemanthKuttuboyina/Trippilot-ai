from __future__ import annotations

from datetime import datetime


def estimate_crowd(
    hour: int,
    weekend: bool = False,
    holiday: bool = False,
    popularity: float = 0.7,
) -> int:
    """Heuristic crowd score (0-100) based on time, calendar and popularity.
    Note: This is an illustrative heuristic prediction, not live footfall data.
    """
    score = 20.0
    if 11 <= hour <= 16:
        score += 30.0
    elif 9 <= hour <= 10 or 17 <= hour <= 18:
        score += 14.0
    elif hour <= 8 or hour >= 20:
        score -= 5.0
    if weekend:
        score += 15.0
    if holiday:
        score += 20.0
    score += max(0.0, min(1.0, popularity)) * 15.0
    return int(max(5, min(100, round(score))))


def crowd_label(score: int) -> str:
    if score < 40:
        return "Low"
    if score < 65:
        return "Moderate"
    return "High"


def hourly_crowd_profile(popularity: float, date_str: str = "2027-01-15") -> list[dict]:
    weekend = False
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        weekend = dt.weekday() >= 5
    except ValueError:
        weekend = False

    profile = []
    for hour in range(8, 22):
        score = estimate_crowd(hour, weekend=weekend, holiday=False, popularity=popularity)
        profile.append(
            {
                "hour": hour,
                "label": f"{hour:02d}:00",
                "score": score,
                "level": crowd_label(score),
            }
        )
    return profile


def calculate_attraction_score(
    rating: float,
    interest_match: float,
    proximity: float,
    affordability: float,
    crowd: float,
    weather: float,
    weights: dict[str, float] | None = None,
) -> tuple[float, dict[str, float]]:
    """Weighted attraction suitability score (0-100)."""
    w = weights or {
        "rating": 0.25,
        "interest_match": 0.25,
        "proximity": 0.15,
        "affordability": 0.15,
        "crowd": 0.10,
        "weather": 0.10,
    }
    total_w = sum(w.values()) or 1.0
    norm_w = {k: v / total_w for k, v in w.items()}

    breakdown = {
        "rating": round(rating, 1),
        "interest_match": round(interest_match, 1),
        "proximity": round(proximity, 1),
        "affordability": round(affordability, 1),
        "crowd_comfort": round(100.0 - crowd, 1),
        "weather": round(weather, 1),
    }
    score = (
        rating * norm_w["rating"]
        + interest_match * norm_w["interest_match"]
        + proximity * norm_w["proximity"]
        + affordability * norm_w["affordability"]
        + (100.0 - crowd) * norm_w["crowd"]
        + weather * norm_w["weather"]
    )
    return round(score, 1), breakdown


def score_attraction(
    attraction: dict,
    interests: list[str],
    distance_km: float = 1.5,
    budget_per_day: float = 100.0,
    rain_probability: int = 15,
    hour: int = 10,
    weekend: bool = False,
) -> tuple[float, dict[str, float]]:
    rating_norm = min(100.0, max(0.0, (attraction["rating"] / 5.0) * 100.0))

    user_tags = {i.strip().lower() for i in interests}
    att_tags = {t.strip().lower() for t in attraction["tags"]}
    if user_tags:
        overlap = len(user_tags & att_tags)
        interest_match = 45.0 + min(55.0, (overlap / min(2, len(user_tags))) * 55.0)
    else:
        interest_match = 70.0

    # Proximity decays smoothly with distance from current cluster/center
    proximity = max(20.0, min(100.0, 100.0 - distance_km * 8.0))

    # Affordability relative to a daily target budget
    price = attraction["price_eur"]
    if price == 0:
        affordability = 100.0
    else:
        ratio = price / max(20.0, budget_per_day * 0.45)
        affordability = max(15.0, min(100.0, 100.0 - ratio * 45.0))

    crowd = estimate_crowd(hour, weekend=weekend, popularity=attraction["popularity"])

    if attraction["indoor"]:
        weather_score = 92.0 if rain_probability >= 40 else 82.0
    else:
        weather_score = max(20.0, 95.0 - rain_probability * 0.9)

    return calculate_attraction_score(
        rating=rating_norm,
        interest_match=interest_match,
        proximity=proximity,
        affordability=affordability,
        crowd=crowd,
        weather=weather_score,
    )
