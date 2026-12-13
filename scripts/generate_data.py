"""Synthetic Data Generator for Hotel Booking and Cancellation Analysis.

Generates 7 interconnected relational CSV tables in data/raw/ for the fictional
Meridian Grand Hospitality Group (MGH), injects controlled data-quality issues,
and writes reports/injected_issues_manifest.csv so cleaning can be audited.

Reproducible: uses fixed random seed (SEED = 42).
No real personal, medical, or payment card data is generated.
"""

from __future__ import annotations

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# Configuration (kept at the top for easy reproducibility & tuning)
# ---------------------------------------------------------------------------
SEED = 42
N_GUESTS = 8500
N_BOOKINGS = 15000
CHECKIN_START = date(2024, 1, 1)
CHECKIN_END = date(2025, 12, 31)
SNAPSHOT_DATE = date(2025, 12, 31)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Monthly demand weights (Peak: Jan, May, Jun, Nov, Dec; Monsoon: Jul-Sep)
MONTH_WEIGHTS = {
    1: 1.20, 2: 0.98, 3: 0.95, 4: 0.92,
    5: 1.15, 6: 1.08, 7: 0.72, 8: 0.70,
    9: 0.76, 10: 1.02, 11: 1.22, 12: 1.32,
}

SEASON_MAP = {
    1: "Peak", 2: "Shoulder", 3: "Shoulder", 4: "Shoulder",
    5: "Peak", 6: "Peak", 7: "Monsoon/Off-Peak", 8: "Monsoon/Off-Peak",
    9: "Monsoon/Off-Peak", 10: "Shoulder", 11: "Peak", 12: "Peak",
}


def sigmoid(x: float) -> float:
    """Numerically safe logistic sigmoid."""
    if x >= 0:
        z = np.exp(-x)
        return float(1.0 / (1.0 + z))
    z = np.exp(x)
    return float(z / (1.0 + z))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    """Write a list of dictionaries to a UTF-8 CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def build_dimension_tables(rng: np.random.Generator) -> tuple[list[dict], list[dict], list[dict], list[dict], list[dict]]:
    """Create hotels, room_types, booking_channels, deposit_policies, and guests."""
    hotels = [
        {"hotel_id": "HTL001", "hotel_name": "Meridian Grand Marine Drive", "city": "Mumbai", "state": "Maharashtra", "region": "West", "hotel_type": "City", "star_rating": 5, "total_rooms": 210, "opened_year": 2014},
        {"hotel_id": "HTL002", "hotel_name": "Meridian Express BKC", "city": "Mumbai", "state": "Maharashtra", "region": "West", "hotel_type": "Business", "star_rating": 4, "total_rooms": 165, "opened_year": 2019},
        {"hotel_id": "HTL003", "hotel_name": "Meridian Imperial Connaught", "city": "New Delhi", "state": "Delhi", "region": "North", "hotel_type": "City", "star_rating": 5, "total_rooms": 240, "opened_year": 2011},
        {"hotel_id": "HTL004", "hotel_name": "Meridian Aerocity Suites", "city": "New Delhi", "state": "Delhi", "region": "North", "hotel_type": "Business", "star_rating": 4, "total_rooms": 180, "opened_year": 2020},
        {"hotel_id": "HTL005", "hotel_name": "Meridian TechPark Whitefield", "city": "Bengaluru", "state": "Karnataka", "region": "South", "hotel_type": "Business", "star_rating": 4, "total_rooms": 195, "opened_year": 2018},
        {"hotel_id": "HTL006", "hotel_name": "Meridian Garden Indiranagar", "city": "Bengaluru", "state": "Karnataka", "region": "South", "hotel_type": "Boutique", "star_rating": 4, "total_rooms": 72, "opened_year": 2021},
        {"hotel_id": "HTL007", "hotel_name": "Meridian Palm Resort Calangute", "city": "Goa", "state": "Goa", "region": "West", "hotel_type": "Resort", "star_rating": 5, "total_rooms": 150, "opened_year": 2016},
        {"hotel_id": "HTL008", "hotel_name": "Meridian Cliff Retreat Palolem", "city": "Goa", "state": "Goa", "region": "West", "hotel_type": "Resort", "star_rating": 4, "total_rooms": 88, "opened_year": 2022},
        {"hotel_id": "HTL009", "hotel_name": "Meridian Heritage Haveli", "city": "Jaipur", "state": "Rajasthan", "region": "North", "hotel_type": "Boutique", "star_rating": 5, "total_rooms": 64, "opened_year": 2015},
        {"hotel_id": "HTL010", "hotel_name": "Meridian Pink City Residency", "city": "Jaipur", "state": "Rajasthan", "region": "North", "hotel_type": "City", "star_rating": 3, "total_rooms": 120, "opened_year": 2017},
        {"hotel_id": "HTL011", "hotel_name": "Meridian Backwater Resort", "city": "Kochi", "state": "Kerala", "region": "South", "hotel_type": "Resort", "star_rating": 5, "total_rooms": 110, "opened_year": 2013},
        {"hotel_id": "HTL012", "hotel_name": "Meridian Harbour Boutique", "city": "Kochi", "state": "Kerala", "region": "South", "hotel_type": "Boutique", "star_rating": 4, "total_rooms": 48, "opened_year": 2020},
    ]

    room_types = [
        {"room_type_id": "RM01", "room_type_name": "Standard", "room_tier": 1, "base_rate_inr": 4200, "max_occupancy": 2, "room_size_sqm": 24},
        {"room_type_id": "RM02", "room_type_name": "Superior", "room_tier": 2, "base_rate_inr": 5600, "max_occupancy": 2, "room_size_sqm": 29},
        {"room_type_id": "RM03", "room_type_name": "Deluxe", "room_tier": 3, "base_rate_inr": 7400, "max_occupancy": 3, "room_size_sqm": 36},
        {"room_type_id": "RM04", "room_type_name": "Executive", "room_tier": 4, "base_rate_inr": 9800, "max_occupancy": 3, "room_size_sqm": 44},
        {"room_type_id": "RM05", "room_type_name": "Suite", "room_tier": 5, "base_rate_inr": 13500, "max_occupancy": 4, "room_size_sqm": 62},
        {"room_type_id": "RM06", "room_type_name": "Family Villa", "room_tier": 6, "base_rate_inr": 18500, "max_occupancy": 5, "room_size_sqm": 88},
    ]

    booking_channels = [
        {"channel_id": "CH01", "channel_name": "Direct Website", "channel_category": "Direct", "commission_rate": 0.00, "booking_team": "Digital Direct"},
        {"channel_id": "CH02", "channel_name": "Mobile App", "channel_category": "Direct", "commission_rate": 0.00, "booking_team": "Digital Direct"},
        {"channel_id": "CH03", "channel_name": "OTA - Booking.com", "channel_category": "OTA", "commission_rate": 0.18, "booking_team": "Distribution"},
        {"channel_id": "CH04", "channel_name": "OTA - MakeMyTrip", "channel_category": "OTA", "commission_rate": 0.16, "booking_team": "Distribution"},
        {"channel_id": "CH05", "channel_name": "Corporate Desk", "channel_category": "Corporate", "commission_rate": 0.02, "booking_team": "Corporate Sales"},
        {"channel_id": "CH06", "channel_name": "Travel Agent", "channel_category": "Partner", "commission_rate": 0.10, "booking_team": "Trade Partners"},
    ]

    deposit_policies = [
        {"policy_id": "POL01", "policy_name": "Non-Refundable", "is_refundable": 0, "cancellation_window_hrs": 0, "deposit_pct": 1.00},
        {"policy_id": "POL02", "policy_name": "Refundable - Free Cancel 48h", "is_refundable": 1, "cancellation_window_hrs": 48, "deposit_pct": 0.00},
        {"policy_id": "POL03", "policy_name": "Refundable - Partial Deposit", "is_refundable": 1, "cancellation_window_hrs": 72, "deposit_pct": 0.25},
        {"policy_id": "POL04", "policy_name": "Pay at Hotel", "is_refundable": 1, "cancellation_window_hrs": 24, "deposit_pct": 0.00},
    ]

    loyalty_choices = ["None", "Silver", "Gold", "Platinum"]
    loyalty_probs = [0.52, 0.25, 0.16, 0.07]
    segment_choices = ["Leisure", "Business", "Family", "Corporate", "Group"]
    segment_probs = [0.36, 0.26, 0.18, 0.12, 0.08]
    country_choices = ["India", "United Kingdom", "United States", "UAE", "Singapore", "Germany", "Australia"]
    country_probs = [0.78, 0.05, 0.05, 0.04, 0.03, 0.03, 0.02]

    guests = []
    base_created = date(2020, 1, 1)
    for i in range(1, N_GUESTS + 1):
        loyalty = str(rng.choice(loyalty_choices, p=loyalty_probs))
        segment = str(rng.choice(segment_choices, p=segment_probs))
        country = str(rng.choice(country_choices, p=country_probs))
        city_tier = (
            str(rng.choice(["Tier 1", "Tier 2", "Tier 3"], p=[0.55, 0.30, 0.15]))
            if country == "India"
            else "International"
        )
        if loyalty == "None":
            prev_completed = int(rng.choice([0, 1], p=[0.85, 0.15]))
            prev_cancels = int(rng.choice([0, 1, 2, 3], p=[0.66, 0.22, 0.09, 0.03]))
        elif loyalty == "Silver":
            prev_completed = int(rng.integers(1, 5))
            prev_cancels = int(rng.choice([0, 1, 2], p=[0.74, 0.20, 0.06]))
        elif loyalty == "Gold":
            prev_completed = int(rng.integers(3, 10))
            prev_cancels = int(rng.choice([0, 1, 2], p=[0.82, 0.15, 0.03]))
        else:
            prev_completed = int(rng.integers(7, 20))
            prev_cancels = int(rng.choice([0, 1], p=[0.90, 0.10]))

        is_repeat = 1 if prev_completed >= 1 else 0
        created_offset = int(rng.integers(0, 1650))
        guests.append({
            "guest_id": f"GST{i:05d}",
            "loyalty_tier": loyalty,
            "guest_segment": segment,
            "country": country,
            "city_tier": city_tier,
            "is_repeat_guest": is_repeat,
            "previous_cancellations": prev_cancels,
            "previous_completed_stays": prev_completed,
            "account_created_date": (base_created + timedelta(days=created_offset)).isoformat(),
        })

    return hotels, room_types, booking_channels, deposit_policies, guests


def build_checkin_pool() -> tuple[list[date], np.ndarray]:
    """Generate all dates in the 24-month check-in window and normalized weights."""
    dates = []
    weights = []
    cur = CHECKIN_START
    while cur <= CHECKIN_END:
        dates.append(cur)
        w = MONTH_WEIGHTS[cur.month]
        if cur.weekday() in (4, 5):  # Friday/Saturday slight boost
            w *= 1.12
        weights.append(w)
        cur += timedelta(days=1)
    probs = np.array(weights, dtype=float)
    probs /= probs.sum()
    return dates, probs


def generate_bookings_and_events(
    rng: np.random.Generator,
    hotels: list[dict],
    room_types: list[dict],
    channels: list[dict],
    policies: list[dict],
    guests: list[dict],
) -> tuple[list[dict], list[dict]]:
    """Generate realistic bookings and corresponding lifecycle event rows."""
    checkin_dates, checkin_probs = build_checkin_pool()
    hotel_weights = np.array([h["total_rooms"] for h in hotels], dtype=float)
    hotel_weights /= hotel_weights.sum()

    channel_probs = [0.22, 0.14, 0.24, 0.20, 0.11, 0.09]
    policy_probs_by_channel = {
        "CH01": [0.22, 0.34, 0.24, 0.20],
        "CH02": [0.20, 0.35, 0.23, 0.22],
        "CH03": [0.08, 0.44, 0.12, 0.36],
        "CH04": [0.10, 0.42, 0.14, 0.34],
        "CH05": [0.18, 0.38, 0.30, 0.14],
        "CH06": [0.12, 0.30, 0.32, 0.26],
    }

    room_idx_by_hotel_type = {
        "City": [0.22, 0.28, 0.26, 0.15, 0.08, 0.01],
        "Business": [0.28, 0.30, 0.24, 0.14, 0.04, 0.00],
        "Resort": [0.10, 0.16, 0.28, 0.18, 0.16, 0.12],
        "Boutique": [0.14, 0.22, 0.30, 0.18, 0.13, 0.03],
    }
    meal_plans = ["Room Only", "BB", "HB", "FB"]
    meal_addon = {"Room Only": 1.00, "BB": 1.08, "HB": 1.18, "FB": 1.28}

    room_map = {r["room_type_id"]: r for r in room_types}
    channel_effect = {
        "CH01": -0.45, "CH02": -0.35, "CH03": 0.60,
        "CH04": 0.45, "CH05": -0.60, "CH06": 0.10,
    }
    policy_effect = {
        "POL01": -1.55, "POL02": 0.55, "POL03": -0.35, "POL04": 0.95,
    }
    loyalty_effect = {
        "None": 0.12, "Silver": -0.10, "Gold": -0.35, "Platinum": -0.55,
    }

    bookings = []
    events = []
    event_counter = 1

    def add_event(booking_id: str, ev_type: str, ev_date: date, notes: str) -> None:
        nonlocal event_counter
        events.append({
            "event_id": f"EVT{event_counter:06d}",
            "booking_id": booking_id,
            "event_type": ev_type,
            "event_timestamp": f"{ev_date.isoformat()} {int(rng.integers(8, 22)):02d}:{int(rng.integers(0, 60)):02d}:00",
            "event_notes": notes,
        })
        event_counter += 1

    for idx in range(1, N_BOOKINGS + 1):
        booking_id = f"BK{idx:06d}"
        hotel = hotels[int(rng.choice(len(hotels), p=hotel_weights))]
        guest = guests[int(rng.integers(0, len(guests)))]
        channel = channels[int(rng.choice(len(channels), p=channel_probs))]
        policy = policies[int(rng.choice(len(policies), p=policy_probs_by_channel[channel["channel_id"]]))]
        rm_probs = room_idx_by_hotel_type[hotel["hotel_type"]]
        room = room_types[int(rng.choice(len(room_types), p=rm_probs))]

        checkin_dt = checkin_dates[int(rng.choice(len(checkin_dates), p=checkin_probs))]
        month = checkin_dt.month
        season = SEASON_MAP[month]

        # Lead time varies by hotel type and channel
        if hotel["hotel_type"] == "Resort":
            lead_time = int(np.clip(rng.gamma(shape=2.2, scale=28.0), 0, 240))
        elif channel["channel_id"] == "CH05":
            lead_time = int(np.clip(rng.gamma(shape=1.6, scale=12.0), 0, 120))
        else:
            lead_time = int(np.clip(rng.gamma(shape=1.8, scale=20.0), 0, 210))

        booking_dt = checkin_dt - timedelta(days=lead_time)

        # Length of stay
        if hotel["hotel_type"] in ("Resort", "Boutique"):
            total_nights = int(rng.choice([1, 2, 3, 4, 5, 6, 7], p=[0.08, 0.22, 0.28, 0.20, 0.12, 0.06, 0.04]))
        else:
            total_nights = int(rng.choice([1, 2, 3, 4, 5], p=[0.30, 0.36, 0.20, 0.10, 0.04]))
        checkout_dt = checkin_dt + timedelta(days=total_nights)

        # Weekend vs week nights
        weekend_nights = 0
        week_nights = 0
        for d_off in range(total_nights):
            if (checkin_dt + timedelta(days=d_off)).weekday() in (4, 5):
                weekend_nights += 1
            else:
                week_nights += 1

        # Party size
        if room["room_type_id"] == "RM06":
            adults = int(rng.choice([2, 3, 4], p=[0.35, 0.40, 0.25]))
            children = int(rng.choice([0, 1, 2], p=[0.20, 0.45, 0.35]))
        elif hotel["hotel_type"] == "Business":
            adults = int(rng.choice([1, 2], p=[0.68, 0.32]))
            children = int(rng.choice([0, 1], p=[0.94, 0.06]))
        else:
            adults = int(rng.choice([1, 2, 3], p=[0.22, 0.64, 0.14]))
            children = int(rng.choice([0, 1, 2], p=[0.66, 0.22, 0.12]))

        meal_probs = [0.22, 0.48, 0.20, 0.10] if hotel["hotel_type"] != "Resort" else [0.10, 0.38, 0.32, 0.20]
        meal_plan = str(rng.choice(meal_plans, p=meal_probs))

        special_requests = int(rng.choice([0, 1, 2, 3], p=[0.46, 0.32, 0.16, 0.06]))
        parking_spaces = int(rng.choice([0, 1], p=[0.84, 0.16]))

        # Pricing (ADR)
        hotel_mult = 0.85 + 0.08 * (hotel["star_rating"] - 3)
        if hotel["hotel_type"] == "Resort":
            season_mult = 1.28 if season == "Peak" else (0.86 if season == "Monsoon/Off-Peak" else 1.02)
        else:
            season_mult = 1.12 if season == "Peak" else (0.94 if season == "Monsoon/Off-Peak" else 1.00)
        weekend_mult = 1.0 + (0.10 * (weekend_nights / total_nights) if hotel["hotel_type"] in ("Resort", "Boutique") else 0.0)
        noise_mult = float(np.clip(rng.normal(1.0, 0.08), 0.78, 1.32))

        adr_inr = round(room["base_rate_inr"] * hotel_mult * season_mult * weekend_mult * meal_addon[meal_plan] * noise_mult, 2)
        adr_ratio = adr_inr / max(room["base_rate_inr"], 1)
        total_value = round(adr_inr * total_nights, 2)
        commission_inr = round(total_value * channel["commission_rate"], 2)

        # Logistic cancellation probability (6 drivers + random noise)
        if lead_time <= 7:
            lt_eff = -0.65
        elif lead_time <= 30:
            lt_eff = -0.15
        elif lead_time <= 60:
            lt_eff = 0.25
        elif lead_time <= 120:
            lt_eff = 0.65
        else:
            lt_eff = 1.15

        eta = (
            -1.45
            + lt_eff
            + policy_effect[policy["policy_id"]]
            + channel_effect[channel["channel_id"]]
            + 0.36 * min(guest["previous_cancellations"], 5)
            + loyalty_effect[guest["loyalty_tier"]]
            - 0.28 * special_requests
            - 0.35 * parking_spaces
            + (0.30 if adr_ratio > 1.25 else 0.0)
            + (0.35 if (hotel["hotel_type"] == "Resort" and season == "Monsoon/Off-Peak") else 0.0)
            + float(rng.normal(0.0, 0.28))
        )
        p_cancel = sigmoid(eta)
        cancelled = rng.random() < p_cancel

        # Status, dates, retained fee, realized revenue, satisfaction
        cancellation_date = ""
        assigned_room_id = room["room_type_id"]
        room_mismatch_flag = 0
        satisfaction_score = ""
        is_no_show = 0

        if cancelled:
            booking_status = "Cancelled"
            is_cancelled = 1
            if lead_time > 0:
                days_before = int(np.clip(rng.beta(2.0, 2.2) * lead_time, 0, lead_time))
            else:
                days_before = 0
            c_dt = checkin_dt - timedelta(days=days_before)
            cancellation_date = c_dt.isoformat()
            # Retained fee logic
            if policy["policy_id"] == "POL01":
                retained_fee = total_value
            elif policy["policy_id"] == "POL03" and days_before <= 3:
                retained_fee = round(total_value * policy["deposit_pct"], 2)
            else:
                retained_fee = 0.0
            realized_rev = retained_fee
            cancel_loss = round(total_value - retained_fee, 2)
            add_event(booking_id, "Created", booking_dt, f"Booked via {channel['channel_name']} ({policy['policy_name']})")
            if rng.random() < 0.14 and days_before > 2:
                mod_dt = booking_dt + timedelta(days=max(1, (lead_time - days_before) // 2))
                add_event(booking_id, "Modified", mod_dt, "Guest updated arrival/room preferences")
            add_event(booking_id, "Cancelled", c_dt, f"Cancelled {days_before} days before check-in")
            if policy["deposit_pct"] > 0 and retained_fee < total_value:
                add_event(booking_id, "Refund Issued", min(c_dt + timedelta(days=3), SNAPSHOT_DATE), f"Refund processed: INR {total_value - retained_fee:.2f}")
        else:
            is_cancelled = 0
            cancel_loss = 0.0
            if checkin_dt > date(2025, 12, 22):
                booking_status = str(rng.choice(["Confirmed", "Checked-In"], p=[0.65, 0.35]))
                retained_fee = round(total_value * policy["deposit_pct"], 2)
                realized_rev = total_value if booking_status == "Checked-In" else 0.0
                add_event(booking_id, "Created", booking_dt, f"Booked via {channel['channel_name']}")
                if booking_status == "Checked-In":
                    add_event(booking_id, "Check-In", checkin_dt, "Guest checked in")
            elif rng.random() < 0.045:
                booking_status = "No-Show"
                is_no_show = 1
                retained_fee = round(total_value * max(policy["deposit_pct"], 0.25 if policy["policy_id"] != "POL04" else 0.0), 2)
                realized_rev = retained_fee
                add_event(booking_id, "Created", booking_dt, f"Booked via {channel['channel_name']}")
                add_event(booking_id, "No-Show", checkin_dt, "Guest did not arrive on check-in date")
            else:
                booking_status = "Completed"
                retained_fee = 0.0
                realized_rev = total_value
                # Occasional room upgrade or mismatch (~8%)
                if rng.random() < 0.08:
                    tier = room_map[room["room_type_id"]]["room_tier"]
                    if tier < 6 and rng.random() < 0.72:
                        assigned_room_id = room_types[tier]["room_type_id"]  # upgrade
                    elif tier > 1:
                        assigned_room_id = room_types[tier - 2]["room_type_id"]  # downgrade
                    room_mismatch_flag = 1 if assigned_room_id != room["room_type_id"] else 0

                base_sat = 4.25 + (0.18 if guest["loyalty_tier"] in ("Gold", "Platinum") else 0.0)
                if room_mismatch_flag:
                    # Slight bump for upgrade, drop for downgrade
                    if room_map[assigned_room_id]["room_tier"] > room_map[room["room_type_id"]]["room_tier"]:
                        base_sat += 0.25
                    else:
                        base_sat -= 0.75
                if special_requests > 0:
                    base_sat += 0.08
                satisfaction_score = round(float(np.clip(rng.normal(base_sat, 0.52), 1.0, 5.0)), 1)

                add_event(booking_id, "Created", booking_dt, f"Booked via {channel['channel_name']}")
                if room_mismatch_flag:
                    add_event(booking_id, "Room Upgraded" if room_map[assigned_room_id]["room_tier"] > room_map[room["room_type_id"]]["room_tier"] else "Modified", checkin_dt, f"Assigned {assigned_room_id} vs reserved {room['room_type_id']}")
                add_event(booking_id, "Check-In", checkin_dt, "Guest checked in")
                add_event(booking_id, "Check-Out", checkout_dt, f"Stay completed; rating={satisfaction_score}")

        bookings.append({
            "booking_id": booking_id,
            "hotel_id": hotel["hotel_id"],
            "guest_id": guest["guest_id"],
            "room_type_id": room["room_type_id"],
            "assigned_room_type_id": assigned_room_id,
            "channel_id": channel["channel_id"],
            "policy_id": policy["policy_id"],
            "booking_date": booking_dt.isoformat(),
            "checkin_date": checkin_dt.isoformat(),
            "checkout_date": checkout_dt.isoformat(),
            "cancellation_date": cancellation_date,
            "lead_time_days": lead_time,
            "total_nights": total_nights,
            "weekend_nights": weekend_nights,
            "week_nights": week_nights,
            "adults": adults,
            "children": children,
            "meal_plan": meal_plan,
            "special_requests": special_requests,
            "parking_spaces": parking_spaces,
            "adr_inr": adr_inr,
            "total_booking_value_inr": total_value,
            "commission_inr": commission_inr,
            "retained_fee_inr": retained_fee,
            "realized_revenue_inr": realized_rev,
            "cancellation_loss_inr": cancel_loss,
            "booking_status": booking_status,
            "is_cancelled": is_cancelled,
            "is_no_show": is_no_show,
            "is_repeat_guest": guest["is_repeat_guest"],
            "room_mismatch_flag": room_mismatch_flag,
            "guest_satisfaction_score": satisfaction_score,
        })

    return bookings, events


def inject_data_quality_issues(
    bookings: list[dict],
    guests: list[dict],
    py_rng: random.Random,
) -> list[dict]:
    """Inject controlled, non-overlapping quality issues and return manifest."""
    manifest: list[dict] = []

    all_indices = list(range(len(bookings)))
    py_rng.shuffle(all_indices)
    cursor = 0

    def take(n: int) -> list[int]:
        nonlocal cursor
        subset = all_indices[cursor:cursor + n]
        cursor += n
        return subset

    # 1. Missing non-key values in bookings (meal_plan, adr_inr, adults)
    miss_meal = take(140)
    for i in miss_meal:
        bookings[i]["meal_plan"] = ""
    manifest.append({"issue": "missing_meal_plan_bookings", "rows_injected": len(miss_meal)})

    miss_adr = take(110)
    for i in miss_adr:
        bookings[i]["adr_inr"] = ""
    manifest.append({"issue": "missing_adr_inr_bookings", "rows_injected": len(miss_adr)})

    miss_adults = take(75)
    for i in miss_adults:
        bookings[i]["adults"] = ""
    manifest.append({"issue": "missing_adults_bookings", "rows_injected": len(miss_adults)})

    # 2. Missing non-key values in guests (country, city_tier)
    guest_indices = list(range(len(guests)))
    py_rng.shuffle(guest_indices)
    for i in guest_indices[:95]:
        guests[i]["country"] = ""
    manifest.append({"issue": "missing_country_guests", "rows_injected": 95})
    for i in guest_indices[95:165]:
        guests[i]["city_tier"] = ""
    manifest.append({"issue": "missing_city_tier_guests", "rows_injected": 70})

    # 3. Inconsistent category labels (case, spaces, spelling)
    dirty_status = ["  cancelled ", "CANCELLED", "Cancelld", "completed ", "COMPLETED", "no show", "No-show  "]
    dirty_status_map = {
        "Cancelled": ["  cancelled ", "CANCELLED", "Cancelld"],
        "Completed": ["completed ", "COMPLETED", "Completdd"],
        "No-Show": ["no show", "No-show  "],
        "Confirmed": ["confirmed ", "CONFIRMED"],
        "Checked-In": ["checked in", "CHECKED-IN "],
    }
    inconsistent_cat = take(240)
    for i in inconsistent_cat:
        st = bookings[i]["booking_status"]
        bookings[i]["booking_status"] = py_rng.choice(dirty_status_map.get(st, [st.upper()]))
    manifest.append({"issue": "inconsistent_booking_status_labels", "rows_injected": len(inconsistent_cat)})

    dirty_meal_map = {
        "Room Only": ["room only", "ROOM ONLY ", "RO"],
        "BB": ["bb", "B&B", "Bed & Breakfast"],
        "HB": ["hb", "Half Board "],
        "FB": ["fb", "Full Board"],
    }
    inconsistent_meal = take(200)
    for i in inconsistent_meal:
        mp = bookings[i]["meal_plan"]
        if mp in dirty_meal_map:
            bookings[i]["meal_plan"] = py_rng.choice(dirty_meal_map[mp])
    manifest.append({"issue": "inconsistent_meal_plan_labels", "rows_injected": len(inconsistent_meal)})

    # 4. Invalid categorical values
    invalid_cat = take(60)
    for i in invalid_cat:
        bookings[i]["meal_plan"] = py_rng.choice(["INVALID_PLAN", "MysteryMeal", "X99"])
    manifest.append({"issue": "invalid_meal_plan_values", "rows_injected": len(invalid_cat)})

    # 5. Incorrect date formats in checkin_date
    bad_date_fmt = take(150)
    for i in bad_date_fmt:
        dt = datetime.strptime(bookings[i]["checkin_date"], "%Y-%m-%d").date()
        bookings[i]["checkin_date"] = py_rng.choice([
            dt.strftime("%d/%m/%Y"),
            dt.strftime("%m-%d-%Y"),
            dt.strftime("%d %b %Y"),
        ])
    manifest.append({"issue": "incorrect_date_format_checkin", "rows_injected": len(bad_date_fmt)})

    # 6. End date earlier than start date / negative duration
    bad_duration = take(55)
    for i in bad_duration:
        ci = datetime.strptime(bookings[i]["checkin_date"], "%Y-%m-%d").date()
        bookings[i]["checkout_date"] = (ci - timedelta(days=py_rng.randint(1, 4))).isoformat()
    manifest.append({"issue": "checkout_before_checkin", "rows_injected": len(bad_duration)})

    # 7. Impossible numeric values (negative ADR, zero nights, extreme outlier ADR)
    neg_adr = take(45)
    for i in neg_adr:
        bookings[i]["adr_inr"] = -abs(float(bookings[i]["adr_inr"]))
    manifest.append({"issue": "negative_adr_inr", "rows_injected": len(neg_adr)})

    zero_nights = take(40)
    for i in zero_nights:
        bookings[i]["total_nights"] = 0
    manifest.append({"issue": "zero_total_nights", "rows_injected": len(zero_nights)})

    outlier_adr = take(25)
    for i in outlier_adr:
        bookings[i]["adr_inr"] = round(py_rng.uniform(165000, 320000), 2)
    manifest.append({"issue": "extreme_outlier_adr_inr", "rows_injected": len(outlier_adr)})

    # 8. Orphan foreign keys
    orphan_hotel = take(30)
    for i in orphan_hotel:
        bookings[i]["hotel_id"] = "HTL999"
    manifest.append({"issue": "orphan_hotel_id_fk", "rows_injected": len(orphan_hotel)})

    orphan_guest = take(25)
    for i in orphan_guest:
        bookings[i]["guest_id"] = "GST99999"
    manifest.append({"issue": "orphan_guest_id_fk", "rows_injected": len(orphan_guest)})

    # 9. Inconsistent flag encodings (Y/N/Yes/No/True/False/1/0)
    mixed_flags = take(220)
    for i in mixed_flags:
        if bookings[i]["is_cancelled"] == 1:
            bookings[i]["is_cancelled"] = py_rng.choice(["Y", "Yes", "True", "true"])
        else:
            bookings[i]["is_cancelled"] = py_rng.choice(["N", "No", "False", "false"])
        if bookings[i]["is_repeat_guest"] == 1:
            bookings[i]["is_repeat_guest"] = py_rng.choice(["Y", "Yes", "True"])
        else:
            bookings[i]["is_repeat_guest"] = py_rng.choice(["N", "No", "False"])
    manifest.append({"issue": "inconsistent_flag_encodings", "rows_injected": len(mixed_flags)})

    # 10. Exact duplicate rows (appended last)
    dup_samples = [dict(bookings[i]) for i in take(180)]
    bookings.extend(dup_samples)
    manifest.append({"issue": "exact_duplicate_booking_rows", "rows_injected": len(dup_samples)})

    # Count legitimately empty values (NOT errors — must be retained)
    legit_null_cancel = sum(1 for b in bookings if b["cancellation_date"] == "")
    legit_null_sat = sum(1 for b in bookings if b["guest_satisfaction_score"] == "")
    manifest.append({"issue": "legitimate_null_cancellation_date_non_error", "rows_injected": legit_null_cancel})
    manifest.append({"issue": "legitimate_null_satisfaction_score_non_error", "rows_injected": legit_null_sat})

    return manifest


def main() -> None:
    rng = np.random.default_rng(SEED)
    py_rng = random.Random(SEED)

    print("Generating dimension tables...")
    hotels, room_types, channels, policies, guests = build_dimension_tables(rng)

    print(f"Generating {N_BOOKINGS:,} bookings and lifecycle events...")
    bookings, events = generate_bookings_and_events(rng, hotels, room_types, channels, policies, guests)

    print("Injecting controlled data-quality issues...")
    manifest = inject_data_quality_issues(bookings, guests, py_rng)

    write_csv(RAW_DIR / "hotels.csv", list(hotels[0].keys()), hotels)
    write_csv(RAW_DIR / "room_types.csv", list(room_types[0].keys()), room_types)
    write_csv(RAW_DIR / "booking_channels.csv", list(channels[0].keys()), channels)
    write_csv(RAW_DIR / "deposit_policies.csv", list(policies[0].keys()), policies)
    write_csv(RAW_DIR / "guests.csv", list(guests[0].keys()), guests)
    write_csv(RAW_DIR / "bookings.csv", list(bookings[0].keys()), bookings)
    write_csv(RAW_DIR / "booking_events.csv", list(events[0].keys()), events)
    write_csv(REPORTS_DIR / "injected_issues_manifest.csv", ["issue", "rows_injected"], manifest)

    print("\n--- Generation Complete ---")
    print(f"  hotels.csv:           {len(hotels):>7,} rows")
    print(f"  room_types.csv:       {len(room_types):>7,} rows")
    print(f"  booking_channels.csv: {len(channels):>7,} rows")
    print(f"  deposit_policies.csv: {len(policies):>7,} rows")
    print(f"  guests.csv:           {len(guests):>7,} rows")
    print(f"  bookings.csv (raw):   {len(bookings):>7,} rows (incl. duplicates)")
    print(f"  booking_events.csv:   {len(events):>7,} rows")
    print(f"  Manifest saved to:    reports/injected_issues_manifest.csv")


if __name__ == "__main__":
    main()
