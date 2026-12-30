from __future__ import annotations

"""Major regions / stops for popular countries worldwide so TripPilot AI can generate
ordered full-country routes for ANY country — not just India.
"""

from app.data.india import INDIA_STATES

COUNTRY_ROUTES: dict[str, list[dict]] = {
    "india": INDIA_STATES,
    "japan": [
        {"state": "Kanto", "city": "Tokyo", "lat": 35.6762, "lon": 139.6503, "highlight": "Shibuya, Senso-ji & modern culture"},
        {"state": "Chubu", "city": "Hakone", "lat": 35.2324, "lon": 139.1069, "highlight": "Mount Fuji views & hot springs"},
        {"state": "Kansai", "city": "Kyoto", "lat": 35.0116, "lon": 135.7681, "highlight": "Fushimi Inari, temples & tea houses"},
        {"state": "Kansai", "city": "Osaka", "lat": 34.6937, "lon": 135.5023, "highlight": "Dotonbori street food & Osaka Castle"},
        {"state": "Chugoku", "city": "Hiroshima", "lat": 34.3853, "lon": 132.4553, "highlight": "Peace Park & Miyajima Island"},
        {"state": "Kyushu", "city": "Fukuoka", "lat": 33.5902, "lon": 130.4017, "highlight": "Ramen stalls & coastal shrines"},
        {"state": "Hokkaido", "city": "Sapporo", "lat": 43.0618, "lon": 141.3545, "highlight": "Snow parks, seafood & alpine nature"},
        {"state": "Okinawa", "city": "Naha", "lat": 26.2124, "lon": 127.6809, "highlight": "Turquoise beaches & island heritage"},
    ],
    "united states": [
        {"state": "New York", "city": "New York", "lat": 40.7128, "lon": -74.0060, "highlight": "Central Park, Statue of Liberty & skyline"},
        {"state": "DC", "city": "Washington DC", "lat": 38.9072, "lon": -77.0369, "highlight": "National Mall & Smithsonian museums"},
        {"state": "Florida", "city": "Miami", "lat": 25.7617, "lon": -80.1918, "highlight": "South Beach, Art Deco & Everglades"},
        {"state": "Illinois", "city": "Chicago", "lat": 41.8781, "lon": -87.6298, "highlight": "Millennium Park & lakefront architecture"},
        {"state": "Texas", "city": "Austin", "lat": 30.2672, "lon": -97.7431, "highlight": "Live music, BBQ & hill country"},
        {"state": "Colorado", "city": "Denver", "lat": 39.7392, "lon": -104.9903, "highlight": "Rocky Mountains gateway"},
        {"state": "Arizona", "city": "Grand Canyon", "lat": 36.1069, "lon": -112.1129, "highlight": "Iconic desert canyon rims"},
        {"state": "Nevada", "city": "Las Vegas", "lat": 36.1699, "lon": -115.1398, "highlight": "Entertainment & Red Rock Canyon"},
        {"state": "California", "city": "Los Angeles", "lat": 34.0522, "lon": -118.2437, "highlight": "Beaches, Hollywood & coastal drives"},
        {"state": "California", "city": "San Francisco", "lat": 37.7749, "lon": -122.4194, "highlight": "Golden Gate Bridge & bay views"},
        {"state": "Washington", "city": "Seattle", "lat": 47.6062, "lon": -122.3321, "highlight": "Space Needle, Pike Place & pines"},
    ],
    "france": [
        {"state": "Île-de-France", "city": "Paris", "lat": 48.8566, "lon": 2.3522, "highlight": "Eiffel Tower, Louvre & Seine"},
        {"state": "Normandy", "city": "Mont-Saint-Michel", "lat": 48.6361, "lon": -1.5115, "highlight": "Tidal island abbey"},
        {"state": "Loire Valley", "city": "Tours", "lat": 47.3941, "lon": 0.6848, "highlight": "Historic châteaux & vineyards"},
        {"state": "Nouvelle-Aquitaine", "city": "Bordeaux", "lat": 44.8378, "lon": -0.5792, "highlight": "Wine country & river quays"},
        {"state": "Auvergne-Rhône-Alpes", "city": "Lyon", "lat": 45.7640, "lon": 4.8357, "highlight": "Gastronomy capital & Old Town"},
        {"state": "Alps", "city": "Chamonix", "lat": 45.9237, "lon": 6.8694, "highlight": "Mont-Blanc & glaciers"},
        {"state": "Provence", "city": "Marseille", "lat": 43.2965, "lon": 5.3698, "highlight": "Calanques & Mediterranean port"},
        {"state": "Côte d'Azur", "city": "Nice", "lat": 43.7102, "lon": 7.2620, "highlight": "Promenade des Anglais & Riviera"},
    ],
    "italy": [
        {"state": "Lombardy", "city": "Milan", "lat": 45.4642, "lon": 9.1900, "highlight": "Duomo, fashion & lakes gateway"},
        {"state": "Veneto", "city": "Venice", "lat": 45.4408, "lon": 12.3155, "highlight": "Grand Canal & historic piazzas"},
        {"state": "Tuscany", "city": "Florence", "lat": 43.7696, "lon": 11.2558, "highlight": "Renaissance art & rolling hills"},
        {"state": "Lazio", "city": "Rome", "lat": 41.9028, "lon": 12.4964, "highlight": "Colosseum, Pantheon & Trastevere"},
        {"state": "Campania", "city": "Naples", "lat": 40.8518, "lon": 14.2681, "highlight": "Pizza, Pompeii & Amalfi Coast"},
        {"state": "Sicily", "city": "Palermo", "lat": 38.1157, "lon": 13.3615, "highlight": "Island markets & coastal temples"},
    ],
    "united kingdom": [
        {"state": "England", "city": "London", "lat": 51.5074, "lon": -0.1278, "highlight": "Big Ben, museums & Thames"},
        {"state": "England", "city": "Oxford", "lat": 51.7520, "lon": -1.2577, "highlight": "Historic university spires"},
        {"state": "England", "city": "Bath", "lat": 51.3758, "lon": -2.3599, "highlight": "Roman Baths & Georgian crescents"},
        {"state": "England", "city": "Manchester", "lat": 53.4808, "lon": -2.2426, "highlight": "Music, canals & culture"},
        {"state": "England", "city": "Lake District", "lat": 54.4609, "lon": -3.0886, "highlight": "Scenic lakes & fell walks"},
        {"state": "Scotland", "city": "Edinburgh", "lat": 55.9533, "lon": -3.1883, "highlight": "Castle, Royal Mile & hills"},
        {"state": "Scotland", "city": "Inverness", "lat": 57.4778, "lon": -4.2247, "highlight": "Highlands & Loch Ness"},
    ],
    "thailand": [
        {"state": "Central", "city": "Bangkok", "lat": 13.7563, "lon": 100.5018, "highlight": "Grand Palace, temples & night markets"},
        {"state": "North", "city": "Chiang Mai", "lat": 18.7883, "lon": 98.9853, "highlight": "Mountain temples & lantern culture"},
        {"state": "South", "city": "Phuket", "lat": 7.8804, "lon": 98.3923, "highlight": "Andaman beaches & island hops"},
        {"state": "South", "city": "Krabi", "lat": 8.0863, "lon": 98.9063, "highlight": "Limestone cliffs & clear bays"},
        {"state": "Gulf", "city": "Koh Samui", "lat": 9.5120, "lon": 100.0136, "highlight": "Palm beaches & waterfalls"},
    ],
    "australia": [
        {"state": "NSW", "city": "Sydney", "lat": -33.8688, "lon": 151.2093, "highlight": "Opera House, Harbour & Bondi"},
        {"state": "Victoria", "city": "Melbourne", "lat": -37.8136, "lon": 144.9631, "highlight": "Laneways, coffee & Great Ocean Road"},
        {"state": "Queensland", "city": "Brisbane", "lat": -27.4698, "lon": 153.0251, "highlight": "Riverfront & Gold Coast"},
        {"state": "Queensland", "city": "Cairns", "lat": -16.9186, "lon": 145.7781, "highlight": "Great Barrier Reef & rainforest"},
        {"state": "NT", "city": "Uluru", "lat": -25.3444, "lon": 131.0369, "highlight": "Red Centre desert icon"},
        {"state": "WA", "city": "Perth", "lat": -31.9505, "lon": 115.8605, "highlight": "Sunset beaches & Rottnest Island"},
    ],
    "germany": [
        {"state": "Berlin", "city": "Berlin", "lat": 52.5200, "lon": 13.4050, "highlight": "Brandenburg Gate & history"},
        {"state": "Hamburg", "city": "Hamburg", "lat": 53.5511, "lon": 9.9937, "highlight": "Harbor canals & architecture"},
        {"state": "NRW", "city": "Cologne", "lat": 50.9375, "lon": 6.9603, "highlight": "Gothic Cathedral & Rhine"},
        {"state": "Hesse", "city": "Frankfurt", "lat": 50.1109, "lon": 8.6821, "highlight": "Skyline & old Römer square"},
        {"state": "Bavaria", "city": "Munich", "lat": 48.1351, "lon": 11.5820, "highlight": "Beer gardens, palaces & Alps"},
    ],
    "spain": [
        {"state": "Catalonia", "city": "Barcelona", "lat": 41.3874, "lon": 2.1686, "highlight": "Sagrada Família & coastal vibe"},
        {"state": "Madrid", "city": "Madrid", "lat": 40.4168, "lon": -3.7038, "highlight": "Prado Museum & plazas"},
        {"state": "Valencia", "city": "Valencia", "lat": 39.4699, "lon": -0.3763, "highlight": "City of Arts & paella"},
        {"state": "Andalusia", "city": "Seville", "lat": 37.3891, "lon": -5.9845, "highlight": "Alcázar & flamenco"},
        {"state": "Andalusia", "city": "Granada", "lat": 37.1773, "lon": -3.5986, "highlight": "Alhambra palace & Sierra Nevada"},
    ],
}

COUNTRY_ALIASES = {
    "usa": "united states",
    "us": "united states",
    "america": "united states",
    "uk": "united kingdom",
    "england": "united kingdom",
    "britain": "united kingdom",
}


def list_supported_countries() -> list[str]:
    return [
        "India",
        "Japan",
        "United States",
        "France",
        "Italy",
        "United Kingdom",
        "Thailand",
        "Australia",
        "Germany",
        "Spain",
    ]


def get_country_stops(country_name: str) -> list[dict]:
    key = country_name.strip().lower()
    key = COUNTRY_ALIASES.get(key, key)
    return COUNTRY_ROUTES.get(key, [])
