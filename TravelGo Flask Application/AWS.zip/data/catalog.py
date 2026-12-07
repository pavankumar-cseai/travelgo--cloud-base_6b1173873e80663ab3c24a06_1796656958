"""Travel inventory catalog and search/filter helpers for TravelGo."""

from __future__ import annotations

from typing import Any

BUSES: list[dict[str, Any]] = [
    {
        "id": "BUS-101",
        "operator": "Shivneri Travels",
        "bus_type": "AC Sleeper",
        "origin": "Mumbai",
        "destination": "Pune",
        "departure": "07:30 AM",
        "arrival": "11:15 AM",
        "duration": "3h 45m",
        "price": 850.0,
        "rating": 4.7,
        "amenities": ["Wi-Fi", "Charging Point", "Blankets", "Water"],
        "rows": 8,
        "layout": "2+2",
        "pre_booked_seats": ["1A", "2B", "4C", "6D"],
    },
    {
        "id": "BUS-102",
        "operator": "Orange Tours & Travels",
        "bus_type": "Volvo Semi-Sleeper",
        "origin": "Bengaluru",
        "destination": "Chennai",
        "departure": "09:15 AM",
        "arrival": "03:45 PM",
        "duration": "6h 30m",
        "price": 720.0,
        "rating": 4.5,
        "amenities": ["Wi-Fi", "Recliner Seats", "USB-C", "Restroom"],
        "rows": 8,
        "layout": "2+2",
        "pre_booked_seats": ["1C", "3A", "5B"],
    },
    {
        "id": "BUS-103",
        "operator": "RSRTC GoldLine",
        "bus_type": "AC Sleeper",
        "origin": "Delhi",
        "destination": "Jaipur",
        "departure": "10:00 PM",
        "arrival": "04:30 AM",
        "duration": "6h 30m",
        "price": 1290.0,
        "rating": 4.8,
        "amenities": ["Lie-Flat Berth", "Wi-Fi", "Snacks", "Reading Light"],
        "rows": 8,
        "layout": "2+2",
        "pre_booked_seats": ["2A", "2C", "7D"],
    },
    {
        "id": "BUS-104",
        "operator": "VRL Logistics",
        "bus_type": "Express Seater",
        "origin": "Hyderabad",
        "destination": "Bengaluru",
        "departure": "01:00 PM",
        "arrival": "10:15 PM",
        "duration": "9h 15m",
        "price": 640.0,
        "rating": 4.3,
        "amenities": ["Wi-Fi", "AC", "Luggage Storage"],
        "rows": 8,
        "layout": "2+2",
        "pre_booked_seats": ["3D", "4A"],
    },
]

TRAINS: list[dict[str, Any]] = [
    {
        "id": "TRN-201",
        "train_number": "20901",
        "name": "Vande Bharat Express",
        "origin": "Mumbai",
        "destination": "Ahmedabad",
        "departure": "06:00 AM",
        "arrival": "11:25 AM",
        "duration": "5h 25m",
        "rating": 4.9,
        "classes": {
            "First Class": 3200.0,
            "Business": 1950.0,
            "Coach": 1150.0,
        },
        "amenities": ["High-Speed Wi-Fi", "Onboard Catering", "Executive Chair", "Power"],
    },
    {
        "id": "TRN-202",
        "train_number": "12050",
        "name": "Gatimaan Express",
        "origin": "Delhi",
        "destination": "Agra",
        "departure": "08:10 AM",
        "arrival": "09:50 AM",
        "duration": "1h 40m",
        "rating": 4.7,
        "classes": {
            "First Class": 2800.0,
            "Business": 1650.0,
            "Coach": 950.0,
        },
        "amenities": ["Wi-Fi", "Meals Included", "Extra Legroom"],
    },
    {
        "id": "TRN-203",
        "train_number": "12951",
        "name": "Mumbai Rajdhani Express",
        "origin": "Mumbai",
        "destination": "Delhi",
        "departure": "05:00 PM",
        "arrival": "08:32 AM",
        "duration": "15h 32m",
        "rating": 4.8,
        "classes": {
            "Sleeper Roomette": 4200.0,
            "Business": 2100.0,
            "Coach": 1250.0,
        },
        "amenities": ["Bedding Included", "Dining Service", "AC Coaches"],
    },
    {
        "id": "TRN-204",
        "train_number": "12007",
        "name": "Shatabdi Express",
        "origin": "Chennai",
        "destination": "Bengaluru",
        "departure": "06:00 AM",
        "arrival": "10:50 AM",
        "duration": "4h 50m",
        "rating": 4.5,
        "classes": {
            "Business": 1550.0,
            "Coach": 890.0,
        },
        "amenities": ["Breakfast Included", "AC Chair Car", "Power Outlets"],
    },
]

FLIGHTS: list[dict[str, Any]] = [
    {
        "id": "FLT-301",
        "airline": "Air India",
        "flight_number": "AI-806",
        "origin": "Mumbai (BOM)",
        "destination": "Delhi (DEL)",
        "departure": "08:45 AM",
        "arrival": "10:55 AM",
        "duration": "2h 10m",
        "stops": "Nonstop",
        "rating": 4.8,
        "classes": {
            "Economy": 5490.0,
            "Premium Economy": 8990.0,
            "Business": 16500.0,
        },
        "amenities": ["In-Flight Meals", "Checked Baggage", "Seatback Screen"],
    },
    {
        "id": "FLT-302",
        "airline": "IndiGo",
        "flight_number": "6E-512",
        "origin": "Bengaluru (BLR)",
        "destination": "Goa (GOI)",
        "departure": "10:30 AM",
        "arrival": "11:45 AM",
        "duration": "1h 15m",
        "stops": "Nonstop",
        "rating": 4.6,
        "classes": {
            "Economy": 4250.0,
            "Premium Economy": 6800.0,
            "Business": 12900.0,
        },
        "amenities": ["Carry-On Included", "Snacks", "USB Power"],
    },
    {
        "id": "FLT-303",
        "airline": "Akasa Air",
        "flight_number": "QP-1124",
        "origin": "Delhi (DEL)",
        "destination": "Hyderabad (HYD)",
        "departure": "02:15 PM",
        "arrival": "04:30 PM",
        "duration": "2h 15m",
        "stops": "Nonstop",
        "rating": 4.7,
        "classes": {
            "Economy": 3890.0,
            "Premium Economy": 5990.0,
            "Business": 11200.0,
        },
        "amenities": ["USB-C Charging", "Beverages", "Extra Legroom"],
    },
    {
        "id": "FLT-304",
        "airline": "SpiceJet",
        "flight_number": "SG-408",
        "origin": "Kolkata (CCU)",
        "destination": "Bengaluru (BLR)",
        "departure": "06:20 AM",
        "arrival": "10:15 AM",
        "duration": "3h 55m",
        "stops": "1 Stop",
        "rating": 4.3,
        "classes": {
            "Economy": 4650.0,
            "Premium Economy": 7400.0,
            "Business": 14200.0,
        },
        "amenities": ["In-Flight Entertainment", "Refreshments"],
    },
]

HOTELS: list[dict[str, Any]] = [
    {
        "id": "HTL-401",
        "name": "The Taj Mahal Palace",
        "city": "Mumbai",
        "neighborhood": "Colaba",
        "tier": "luxury",
        "stars": 5,
        "rating": 4.9,
        "price_per_night": 14500.0,
        "room_types": {
            "Deluxe King Suite": 14500.0,
            "Executive Sea View Suite": 21000.0,
        },
        "amenities": ["Jiva Spa", "Sea-Facing Pool", "Fine Dining", "Butler Service", "Gym"],
        "description": "Iconic five-star waterfront palace overlooking the Gateway of India.",
    },
    {
        "id": "HTL-402",
        "name": "UrbanNest Pod & Stay",
        "city": "Mumbai",
        "neighborhood": "Andheri East",
        "tier": "budget",
        "stars": 3,
        "rating": 4.4,
        "price_per_night": 2200.0,
        "room_types": {
            "Cozy Queen Room": 2200.0,
            "Twin Smart Room": 2750.0,
        },
        "amenities": ["Free Wi-Fi", "24/7 Check-in", "Chai & Coffee Bar", "Metro Access"],
        "description": "Crisp, modern budget stay minutes from Mumbai Metro and the airport.",
    },
    {
        "id": "HTL-403",
        "name": "The Leela Palace",
        "city": "Bengaluru",
        "neighborhood": "Old Airport Road",
        "tier": "luxury",
        "stars": 5,
        "rating": 4.8,
        "price_per_night": 12800.0,
        "room_types": {
            "Royal Premier King": 12800.0,
            "Maharaja Terrace Suite": 24000.0,
        },
        "amenities": ["Ayurvedic Spa", "Fine Dining", "Valet", "Lagoon Pool"],
        "description": "Lush garden palace with royal architecture and world-class wellness amenities.",
    },
    {
        "id": "HTL-404",
        "name": "BloomHub Express",
        "city": "Bengaluru",
        "neighborhood": "Koramangala",
        "tier": "budget",
        "stars": 3,
        "rating": 4.3,
        "price_per_night": 2450.0,
        "room_types": {
            "Standard Double": 2450.0,
            "City View Queen": 2950.0,
        },
        "amenities": ["Free Breakfast", "Wi-Fi", "Luggage Storage"],
        "description": "Walkable, value-packed stay in the heart of Koramangala.",
    },
    {
        "id": "HTL-405",
        "name": "Rambagh Heritage Palace",
        "city": "Jaipur",
        "neighborhood": "Bhawani Singh Road",
        "tier": "luxury",
        "stars": 5,
        "rating": 4.9,
        "price_per_night": 15900.0,
        "room_types": {
            "Palace Garden Suite": 15900.0,
            "Royal Courtyard Loft": 26500.0,
        },
        "amenities": ["Heated Pool", "Private Courtyards", "Spa", "Chauffeur"],
        "description": "Regal Jaipur sanctuary with manicured gardens and signature Rajasthani hospitality.",
    },
    {
        "id": "HTL-406",
        "name": "Connaught Budget Suites",
        "city": "Delhi",
        "neighborhood": "Connaught Place",
        "tier": "budget",
        "stars": 3,
        "rating": 4.2,
        "price_per_night": 1890.0,
        "room_types": {
            "Essential Studio": 1890.0,
            "Family Double": 2600.0,
        },
        "amenities": ["Free Wi-Fi", "Kitchenette", "Express Check-out"],
        "description": "Smart, affordable suites in central Delhi steps from Rajiv Chowk Metro.",
    },
]


def generate_bus_seat_map(bus: dict[str, Any], booked_seats: set[str] | None = None) -> list[dict[str, Any]]:
    """Build a structured 2+2 bus seat layout with availability status."""
    taken = set(bus.get("pre_booked_seats", []))
    if booked_seats:
        taken.update(booked_seats)

    columns = ["A", "B", "C", "D"]
    rows: list[dict[str, Any]] = []
    for row_num in range(1, bus.get("rows", 8) + 1):
        row_seats = []
        for col in columns:
            label = f"{row_num}{col}"
            seat_type = "Window" if col in ("A", "D") else "Aisle"
            row_seats.append(
                {
                    "label": label,
                    "column": col,
                    "seat_type": seat_type,
                    "is_booked": label in taken,
                }
            )
        rows.append({"row": row_num, "seats": row_seats})
    return rows


def search_buses(origin: str = "", destination: str = "", bus_type: str = "") -> list[dict[str, Any]]:
    """Filter buses by origin, destination, and bus type."""
    o = origin.strip().lower()
    d = destination.strip().lower()
    t = bus_type.strip().lower()
    results = []
    for b in BUSES:
        if o and o not in b["origin"].lower():
            continue
        if d and d not in b["destination"].lower():
            continue
        if t and t != "all" and t not in b["bus_type"].lower():
            continue
        results.append(b)
    return results


def search_trains(origin: str = "", destination: str = "", travel_class: str = "") -> list[dict[str, Any]]:
    """Filter trains by origin, destination, and available class."""
    o = origin.strip().lower()
    d = destination.strip().lower()
    c = travel_class.strip().lower()
    results = []
    for tr in TRAINS:
        if o and o not in tr["origin"].lower():
            continue
        if d and d not in tr["destination"].lower():
            continue
        if c and c != "all" and not any(c in cls.lower() for cls in tr["classes"]):
            continue
        results.append(tr)
    return results


def search_flights(
    origin: str = "",
    destination: str = "",
    cabin_class: str = "",
    stops: str = "",
) -> list[dict[str, Any]]:
    """Filter flights by origin, destination, cabin class, and stops."""
    o = origin.strip().lower()
    d = destination.strip().lower()
    c = cabin_class.strip().lower()
    s = stops.strip().lower()
    results = []
    for fl in FLIGHTS:
        if o and o not in fl["origin"].lower():
            continue
        if d and d not in fl["destination"].lower():
            continue
        if c and c != "all" and not any(c in cls.lower() for cls in fl["classes"]):
            continue
        if s and s != "all" and s not in fl["stops"].lower():
            continue
        results.append(fl)
    return results


def search_hotels(
    city: str = "",
    tier: str = "",
    max_price: float | None = None,
    min_stars: int | None = None,
) -> list[dict[str, Any]]:
    """Filter hotels by city, luxury/budget tier, max nightly price, and star rating."""
    c = city.strip().lower()
    t = tier.strip().lower()
    results = []
    for h in HOTELS:
        if c and c not in h["city"].lower() and c not in h["neighborhood"].lower():
            continue
        if t and t != "all" and h["tier"].lower() != t:
            continue
        if max_price is not None and h["price_per_night"] > max_price:
            continue
        if min_stars is not None and h["stars"] < min_stars:
            continue
        results.append(h)
    return results


def get_item_by_category_and_id(category: str, item_id: str) -> dict[str, Any] | None:
    """Look up an item across buses, trains, flights, or hotels."""
    mapping = {
        "bus": BUSES,
        "train": TRAINS,
        "flight": FLIGHTS,
        "hotel": HOTELS,
    }
    collection = mapping.get(category.lower(), [])
    for item in collection:
        if item["id"] == item_id:
            return item
    return None
