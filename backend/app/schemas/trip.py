from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field

TransportMode = Literal["car", "train", "motorcycle", "bicycle", "walking", "mixed", "flight"]
TravelPace = Literal["relaxed", "balanced", "packed"]
PlanningMode = Literal["nearby", "fixed", "ai_selected", "manual"]
ReplanReason = Literal["rain", "closure", "missed_train", "tired", "budget_cut"]


class DestinationInput(BaseModel):
    city: str
    country: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    days: int = Field(ge=1, le=21, default=1)


class FlightLeg(BaseModel):
    flight_id: str
    origin: str
    destination: str
    airline: str = "Direct / Multi-carrier"
    flight_number: str = ""
    departure_date: str = ""
    departure_time: str = "09:00"
    arrival_time: str = "12:00"
    distance_km: float = 0.0
    duration_minutes: int = 180
    price_eur: float = 0.0
    booking_ref: str = ""
    notes: str = ""


class CustomStopRequest(BaseModel):
    day_number: int = 1
    kind: Literal["attraction", "meal", "transfer_city", "rest"] = "attraction"
    title: str
    start_time: str = "10:00"
    duration_minutes: int = Field(ge=15, le=720, default=90)
    estimated_cost_eur: float = Field(ge=0.0, default=0.0)
    indoor: bool = True
    notes: str = ""
    lat: Optional[float] = None
    lon: Optional[float] = None


class AddFlightRequest(BaseModel):
    origin: str
    destination: str
    airline: str = ""
    flight_number: str = ""
    departure_date: str = ""
    departure_time: str = "09:00"
    arrival_time: str = "12:30"
    price_eur: float = Field(ge=0.0, default=180.0)
    booking_ref: str = ""
    notes: str = ""
    add_to_day: Optional[int] = None


class TripGenerateRequest(BaseModel):
    planning_mode: PlanningMode = "fixed"
    origin: str = "Paris"
    origin_lat: Optional[float] = None
    origin_lon: Optional[float] = None
    departure_date: str = "2027-01-15"
    destinations: list[DestinationInput] = Field(default_factory=list)
    available_hours: int = Field(default=8, ge=2, le=14)
    duration_days: int = Field(default=6, ge=1, le=14)
    transport_mode: TransportMode = "mixed"
    budget_per_person: float = Field(default=600.0, ge=50.0, le=20000.0)
    travellers: int = Field(default=1, ge=1, le=20)
    pace: TravelPace = "balanced"
    interests: list[str] = Field(default_factory=lambda: ["sightseeing", "history", "food"])
    return_to_origin: bool = False
    prompt: Optional[str] = None


class AttractionOut(BaseModel):
    id: str
    city: str
    country: str
    name: str
    category: str
    tags: list[str]
    lat: float
    lon: float
    rating: float
    popularity: float
    price_eur: float
    visit_minutes: int
    opening_hour: int
    closing_hour: int
    indoor: bool
    accessibility: str
    description: str
    queue_minutes: int
    image_hint: str
    score: float = 0.0
    score_breakdown: dict[str, float] = Field(default_factory=dict)


class TransferLeg(BaseModel):
    from_name: str
    to_name: str
    mode: str
    distance_km: float
    duration_minutes: int
    cost_eur: float
    notes: str = ""


class ScheduledStop(BaseModel):
    stop_id: str
    kind: Literal["attraction", "meal", "transfer_city", "rest"]
    title: str
    start_time: str
    end_time: str
    duration_minutes: int
    crowd_score: int = 0
    crowd_label: str = "Low"
    estimated_cost_eur: float = 0.0
    completed: bool = False
    ai_reason: str = ""
    attraction: Optional[AttractionOut] = None
    transfer_before: Optional[TransferLeg] = None
    alternatives: list[AttractionOut] = Field(default_factory=list)
    replaced_from: Optional[str] = None


class DayPlan(BaseModel):
    day_number: int
    date: str
    city: str
    country: str
    summary: str
    transport_mode: str
    total_distance_km: float
    estimated_cost_eur: float
    weather_summary: str
    temperature_c: float
    rain_probability: int
    stops: list[ScheduledStop]


class BudgetBreakdown(BaseModel):
    total_group_eur: float
    per_person_eur: float
    transport_eur: float
    fuel_eur: float
    rental_eur: float
    tolls_parking_eur: float
    accommodation_eur: float
    food_eur: float
    tickets_eur: float
    within_budget: bool
    notes: str


class TripResponse(BaseModel):
    id: str
    title: str
    subtitle: str
    planning_mode: PlanningMode
    origin: str
    departure_date: str
    duration_days: int
    travellers: int
    transport_mode: TransportMode
    pace: TravelPace
    budget_per_person: float
    interests: list[str]
    cities: list[str]
    countries: list[str]
    total_distance_km: float
    budget: BudgetBreakdown
    days: list[DayPlan]
    flights: list[FlightLeg] = Field(default_factory=list)
    ai_overview: str
    replan_history: list[str] = Field(default_factory=list)


class ReplanRequest(BaseModel):
    day_number: int = 1
    reason: ReplanReason
    closed_stop_id: Optional[str] = None
    completed_stop_ids: list[str] = Field(default_factory=list)
    delay_minutes: int = 60


class RouteOptimizeRequest(BaseModel):
    attraction_ids: list[str]
    transport_mode: TransportMode = "walking"


class RouteCompareRequest(BaseModel):
    origin_city: str
    destination_city: str
    distance_km: Optional[float] = None
    travellers: int = 1


class BudgetEstimateRequest(BaseModel):
    duration_days: int = Field(default=6, ge=1, le=30)
    travellers: int = Field(default=5, ge=1, le=20)
    total_distance_km: float = Field(default=1400.0, ge=0.0, le=20000.0)
    fuel_l_per_100km: float = Field(default=8.0, ge=0.0, le=25.0)
    fuel_price_eur: float = Field(default=1.80, ge=0.0, le=5.0)
    hotel_per_person_night: float = Field(default=35.0, ge=0.0, le=1000.0)
    food_per_person_day: float = Field(default=25.0, ge=0.0, le=500.0)
    car_rental_per_day: float = Field(default=60.0, ge=0.0, le=500.0)
    tolls_parking_group: float = Field(default=120.0, ge=0.0, le=5000.0)
    tickets_per_person: float = Field(default=70.0, ge=0.0, le=2000.0)
