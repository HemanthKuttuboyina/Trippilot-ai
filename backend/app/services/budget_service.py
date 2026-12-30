from __future__ import annotations

from app.schemas.trip import BudgetBreakdown, BudgetEstimateRequest


def estimate_road_trip_budget(req: BudgetEstimateRequest) -> dict:
    liters = (req.total_distance_km / 100.0) * req.fuel_l_per_100km
    fuel = round(liters * req.fuel_price_eur, 2)
    rental = round(req.duration_days * req.car_rental_per_day, 2)
    nights = max(0, req.duration_days - 1)
    accommodation = round(nights * req.hotel_per_person_night * req.travellers, 2)
    food = round(req.duration_days * req.food_per_person_day * req.travellers, 2)
    tolls = round(req.tolls_parking_group, 2)
    tickets = round(req.tickets_per_person * req.travellers, 2)
    total = round(fuel + rental + accommodation + food + tolls + tickets, 2)
    per_person = round(total / max(1, req.travellers), 2)

    return {
        "total_group_eur": total,
        "per_person_eur": per_person,
        "fuel_eur": fuel,
        "rental_eur": rental,
        "accommodation_eur": accommodation,
        "food_eur": food,
        "tolls_parking_eur": tolls,
        "tickets_eur": tickets,
        "nights": nights,
        "notes": "Illustrative estimate assuming one shared vehicle and one fewer hotel night than trip days.",
    }


def build_trip_budget(
    duration_days: int,
    travellers: int,
    transport_mode: str,
    total_distance_km: float,
    ticket_sum_per_person: float,
    intercity_cost_per_person: float,
    city_avg_hotels: list[float],
    city_avg_foods: list[float],
    budget_target_per_person: float,
) -> BudgetBreakdown:
    nights = max(0, duration_days - 1)
    avg_hotel = (sum(city_avg_hotels) / len(city_avg_hotels)) if city_avg_hotels else 85.0
    avg_food = (sum(city_avg_foods) / len(city_avg_foods)) if city_avg_foods else 28.0

    # Shared hotel room estimate for groups
    hotel_per_person_night = avg_hotel * (0.62 if travellers >= 2 else 1.0)
    accommodation_group = round(nights * hotel_per_person_night * travellers, 2)
    food_group = round(duration_days * avg_food * travellers, 2)
    tickets_group = round(ticket_sum_per_person * travellers, 2)

    fuel_group = 0.0
    rental_group = 0.0
    tolls_group = 0.0
    transport_group = 0.0

    if transport_mode in ("car", "motorcycle"):
        l_per_100 = 7.5 if transport_mode == "car" else 4.5
        fuel_group = round((total_distance_km / 100.0) * l_per_100 * 1.80, 2)
        rental_per_day = 58.0 if transport_mode == "car" else 42.0
        rental_group = round(duration_days * rental_per_day, 2)
        tolls_group = round(max(15.0, total_distance_km * 0.08), 2)
        transport_group = round(fuel_group + rental_group + tolls_group, 2)
    elif transport_mode in ("walking", "bicycle"):
        transport_group = round(duration_days * (0.0 if transport_mode == "walking" else 14.0) * travellers, 2)
    else:
        transport_group = round(intercity_cost_per_person * travellers, 2)

    total_group = round(transport_group + accommodation_group + food_group + tickets_group, 2)
    per_person = round(total_group / max(1, travellers), 2)
    within = per_person <= budget_target_per_person

    notes = (
        f"Estimated {nights} night(s) shared lodging, daily meals & {transport_mode} transport. "
        + ("Fits within your target budget." if within else f"Approx. €{per_person - budget_target_per_person:.0f}/person above target — consider relaxed pace or fewer paid attractions.")
    )

    return BudgetBreakdown(
        total_group_eur=total_group,
        per_person_eur=per_person,
        transport_eur=transport_group,
        fuel_eur=fuel_group,
        rental_eur=rental_group,
        tolls_parking_eur=tolls_group,
        accommodation_eur=accommodation_group,
        food_eur=food_group,
        tickets_eur=tickets_group,
        within_budget=within,
        notes=notes,
    )
