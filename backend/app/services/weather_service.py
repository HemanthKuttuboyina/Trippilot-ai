from __future__ import annotations

import httpx

# Representative seasonal weather fallback if Open-Meteo is unreachable
SEASONAL_FALLBACK = {
    "paris": (9.5, "Partly cloudy", 25),
    "zurich": (3.2, "Crisp alpine breeze", 20),
    "milan": (7.8, "Clear skies", 15),
    "chamonix": (-1.5, "Light mountain snow", 35),
    "rome": (13.4, "Mild sunshine", 10),
    "amsterdam": (6.8, "Scattered clouds", 40),
}


async def get_weather_forecast(city: str, lat: float, lon: float) -> dict:
    """Fetch live current/daily forecast from Open-Meteo with safe fallback."""
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat:.4f}&longitude={lon:.4f}"
        f"&current=temperature_2m,precipitation_probability,weather_code"
        f"&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        f"&forecast_days=5&timezone=auto"
    )
    try:
        async with httpx.AsyncClient(timeout=3.5) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                curr = data.get("current", {})
                temp = float(curr.get("temperature_2m", 12.0))
                rain = int(curr.get("precipitation_probability") or 15)
                code = int(curr.get("weather_code") or 1)
                summary = _wmo_to_text(code)
                daily = data.get("daily", {})
                days = []
                for idx, d_str in enumerate(daily.get("time", [])):
                    days.append(
                        {
                            "date": d_str,
                            "temp_max": daily.get("temperature_2m_max", [temp])[idx],
                            "temp_min": daily.get("temperature_2m_min", [temp - 4])[idx],
                            "rain_probability": int(daily.get("precipitation_probability_max", [rain])[idx] or 0),
                        }
                    )
                return {
                    "city": city,
                    "source": "open-meteo-live",
                    "temperature_c": round(temp, 1),
                    "rain_probability": rain,
                    "summary": summary,
                    "daily": days,
                }
    except Exception:
        pass

    key = city.strip().lower()
    temp, summary, rain = SEASONAL_FALLBACK.get(key, (11.0, "Partly cloudy", 20))
    return {
        "city": city,
        "source": "illustrative-fallback",
        "temperature_c": temp,
        "rain_probability": rain,
        "summary": summary,
        "daily": [],
    }


def _wmo_to_text(code: int) -> str:
    if code == 0:
        return "Clear sky"
    if code in (1, 2, 3):
        return "Partly cloudy"
    if code in (45, 48):
        return "Misty"
    if code in (51, 53, 55, 61, 63, 65, 80, 81, 82):
        return "Rain showers"
    if code in (71, 73, 75, 77, 85, 86):
        return "Snowfall"
    if code in (95, 96, 99):
        return "Thunderstorm"
    return "Variable skies"
