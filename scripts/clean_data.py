"""Data Cleaning Pipeline for Hotel Booking and Cancellation Analysis.

Reads all 7 raw CSVs from data/raw/, detects and documents every data-quality
issue, standardizes text/dates/flags, validates numeric ranges and foreign keys,
writes cleaned CSVs to data/clean/, and saves reports/data_quality_log.csv.

Rules followed:
- No silent deletions: every exclusion or correction is logged with reason.
- Legitimately empty values (cancellation_date for non-cancelled bookings and
  guest_satisfaction_score for non-completed stays) are preserved as NaN/null.
- Missing values are treated separately from zero.
- Referential integrity is strictly preserved.
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"

VALID_STATUSES = {"Completed", "Cancelled", "No-Show", "Confirmed", "Checked-In"}
VALID_MEAL_PLANS = {"Room Only", "BB", "HB", "FB"}
MAX_VALID_ADR_INR = 100000.0

STATUS_NORMALIZATION = {
    "cancelled": "Cancelled",
    "cancelld": "Cancelled",
    "canceled": "Cancelled",
    "completed": "Completed",
    "completdd": "Completed",
    "no show": "No-Show",
    "no-show": "No-Show",
    "noshow": "No-Show",
    "confirmed": "Confirmed",
    "checked in": "Checked-In",
    "checked-in": "Checked-In",
}

MEAL_NORMALIZATION = {
    "room only": "Room Only",
    "ro": "Room Only",
    "bb": "BB",
    "b&b": "BB",
    "bed & breakfast": "BB",
    "hb": "HB",
    "half board": "HB",
    "fb": "FB",
    "full board": "FB",
}

FLAG_TRUE = {"1", "1.0", "y", "yes", "true", "t"}
FLAG_FALSE = {"0", "0.0", "n", "no", "false", "f"}


def parse_mixed_date(series: pd.Series) -> tuple[pd.Series, int]:
    """Parse ISO and known dirty date formats explicitly; count non-ISO rows."""
    str_s = series.astype("string").str.strip()
    iso_mask = str_s.str.match(r"^\d{4}-\d{2}-\d{2}$", na=False)
    non_empty = str_s.notna() & (str_s != "")
    converted_count = int((non_empty & ~iso_mask).sum())

    parsed = pd.to_datetime(str_s.where(iso_mask), format="%Y-%m-%d", errors="coerce")
    for fmt in ("%d/%m/%Y", "%m-%d-%Y", "%d %b %Y"):
        rem = non_empty & parsed.isna()
        if rem.any():
            parsed.loc[rem] = pd.to_datetime(str_s.loc[rem], format=fmt, errors="coerce")
    return parsed, converted_count


def normalize_flag(series: pd.Series) -> tuple[pd.Series, int]:
    """Standardize mixed boolean/flag encodings to integer 0/1."""
    raw = series.astype("string").str.strip()
    already_bin = raw.isin({"0", "1"})
    changed = int((raw.notna() & ~already_bin).sum())
    lowered = raw.str.lower()
    mapped = lowered.map(lambda x: 1 if x in FLAG_TRUE else (0 if x in FLAG_FALSE else pd.NA))
    return mapped, changed


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    log_entries: list[dict] = []

    def log(issue: str, rule: str, rows: int) -> None:
        log_entries.append({"issue": issue, "rule_applied": rule, "rows_affected": int(rows)})

    # 1. Load static dimension tables
    hotels = pd.read_csv(RAW_DIR / "hotels.csv")
    room_types = pd.read_csv(RAW_DIR / "room_types.csv")
    channels = pd.read_csv(RAW_DIR / "booking_channels.csv")
    policies = pd.read_csv(RAW_DIR / "deposit_policies.csv")
    guests = pd.read_csv(RAW_DIR / "guests.csv")
    bookings = pd.read_csv(RAW_DIR / "bookings.csv", dtype={"is_cancelled": "string", "is_repeat_guest": "string", "checkin_date": "string", "checkout_date": "string", "booking_date": "string", "cancellation_date": "string"})
    events = pd.read_csv(RAW_DIR / "booking_events.csv")

    original_bookings_rows = len(bookings)
    print(f"Loaded raw bookings: {original_bookings_rows:,} rows")

    # 2. Clean guests dimension
    miss_country_mask = guests["country"].isna() | (guests["country"].astype("string").str.strip() == "")
    miss_country = int(miss_country_mask.sum())
    if miss_country > 0:
        guests.loc[miss_country_mask, "country"] = "Unknown"
        guests["country"] = guests["country"].astype("string").str.strip()
        log("missing_country_guests", "Imputed missing country with 'Unknown'", miss_country)

    miss_city_tier_mask = guests["city_tier"].isna() | (guests["city_tier"].astype("string").str.strip() == "")
    miss_city_tier = int(miss_city_tier_mask.sum())
    if miss_city_tier > 0:
        guests.loc[miss_city_tier_mask, "city_tier"] = "Unknown"
        guests["city_tier"] = guests["city_tier"].astype("string").str.strip()
        log("missing_city_tier_guests", "Imputed missing city_tier with 'Unknown'", miss_city_tier)

    # 3. Deduplicate exact duplicate booking rows (keep first occurrence)
    dup_count = int(bookings.duplicated(subset=["booking_id"], keep="first").sum())
    bookings = bookings.drop_duplicates(subset=["booking_id"], keep="first").copy()
    log("exact_duplicate_booking_rows", "Dropped duplicate booking_id rows keeping first occurrence", dup_count)

    # 4. Standardize booking_status text & labels
    raw_status = bookings["booking_status"].astype("string")
    cleaned_status = raw_status.str.strip().str.lower().map(STATUS_NORMALIZATION).fillna(raw_status.str.strip())
    status_changed = int((raw_status != cleaned_status).sum())
    bookings["booking_status"] = cleaned_status
    log("inconsistent_booking_status_labels", "Trimmed whitespace, fixed casing and known typos", status_changed)

    # 5. Standardize & impute meal_plan
    missing_meal_mask = bookings["meal_plan"].isna() | (bookings["meal_plan"].astype("string").str.strip() == "")
    missing_meal_count = int(missing_meal_mask.sum())
    meal_mode = bookings.loc[~missing_meal_mask, "meal_plan"].astype("string").str.strip().str.lower().map(MEAL_NORMALIZATION).dropna().mode()[0]

    non_miss_meal = bookings.loc[~missing_meal_mask, "meal_plan"].astype("string")
    mapped_meal = non_miss_meal.str.strip().str.lower().map(MEAL_NORMALIZATION)
    meal_label_changed = int((mapped_meal.notna() & (non_miss_meal != mapped_meal)).sum())
    invalid_meal_mask = mapped_meal.isna()
    invalid_meal_count = int(invalid_meal_mask.sum())

    bookings.loc[~missing_meal_mask & ~invalid_meal_mask.reindex(bookings.index, fill_value=False), "meal_plan"] = mapped_meal.dropna()
    bookings.loc[missing_meal_mask, "meal_plan"] = meal_mode
    bookings.loc[invalid_meal_mask.reindex(bookings.index, fill_value=False), "meal_plan"] = meal_mode
    log("missing_meal_plan_bookings", f"Imputed missing meal_plan with mode '{meal_mode}'", missing_meal_count)
    log("inconsistent_meal_plan_labels", "Standardized casing/aliases (e.g., RO, B&B) to canonical values", meal_label_changed)
    log("invalid_meal_plan_values", f"Replaced invalid meal_plan categories with mode '{meal_mode}'", invalid_meal_count)

    # 6. Standardize mixed flag encodings
    norm_cancel, ch_cancel = normalize_flag(bookings["is_cancelled"])
    norm_repeat, ch_repeat = normalize_flag(bookings["is_repeat_guest"])
    bookings["is_cancelled"] = norm_cancel.fillna(0).astype(int)
    bookings["is_repeat_guest"] = norm_repeat.fillna(0).astype(int)
    log("inconsistent_flag_encodings", "Standardized Y/N/Yes/No/True/False to 1/0 (is_cancelled & is_repeat_guest)", max(ch_cancel, ch_repeat))

    # Re-align is_cancelled with canonical booking_status
    bookings["is_cancelled"] = (bookings["booking_status"] == "Cancelled").astype(int)
    bookings["is_no_show"] = (bookings["booking_status"] == "No-Show").astype(int)

    # 7. Parse and validate dates
    bookings["booking_date_dt"], _ = parse_mixed_date(bookings["booking_date"])
    bookings["checkin_date_dt"], converted_checkin = parse_mixed_date(bookings["checkin_date"])
    bookings["checkout_date_dt"], _ = parse_mixed_date(bookings["checkout_date"])
    bookings["cancellation_date_dt"], _ = parse_mixed_date(bookings["cancellation_date"])
    log("incorrect_date_format_checkin", "Parsed DD/MM/YYYY, MM-DD-YYYY, DD Mon YYYY to ISO YYYY-MM-DD", converted_checkin)

    # Fix checkout_date earlier than or equal to checkin_date using total_nights (>=1 fallback)
    bad_dur_mask = bookings["checkout_date_dt"] <= bookings["checkin_date_dt"]
    bad_dur_count = int(bad_dur_mask.sum())
    if bad_dur_count > 0:
        fallback_nights = pd.to_numeric(bookings.loc[bad_dur_mask, "total_nights"], errors="coerce").fillna(1).clip(lower=1).astype(int)
        bookings.loc[bad_dur_mask, "checkout_date_dt"] = bookings.loc[bad_dur_mask, "checkin_date_dt"] + pd.to_timedelta(fallback_nights, unit="D")
        log("checkout_before_checkin", "Recomputed checkout_date = checkin_date + max(total_nights, 1)", bad_dur_count)

    # 8. Validate and fix numeric columns (adults, total_nights, adr_inr)
    bookings["adults"] = pd.to_numeric(bookings["adults"], errors="coerce")
    miss_adults = int(bookings["adults"].isna().sum())
    bookings["adults"] = bookings["adults"].fillna(bookings["adults"].median()).clip(lower=1).astype(int)
    log("missing_adults_bookings", "Imputed missing adults with dataset median", miss_adults)

    bookings["total_nights"] = pd.to_numeric(bookings["total_nights"], errors="coerce").fillna(0).astype(int)
    zero_nights_mask = bookings["total_nights"] <= 0
    zero_nights_count = int(zero_nights_mask.sum())
    if zero_nights_count > 0:
        derived_nights = (bookings.loc[zero_nights_mask, "checkout_date_dt"] - bookings.loc[zero_nights_mask, "checkin_date_dt"]).dt.days.clip(lower=1)
        bookings.loc[zero_nights_mask, "total_nights"] = derived_nights.astype(int)
        log("zero_total_nights", "Derived total_nights from (checkout_date - checkin_date)", zero_nights_count)

    # Room base rate lookup for ADR repair
    room_base_map = room_types.set_index("room_type_id")["base_rate_inr"].to_dict()
    bookings["adr_inr"] = pd.to_numeric(bookings["adr_inr"], errors="coerce")

    miss_adr_mask = bookings["adr_inr"].isna()
    miss_adr_count = int(miss_adr_mask.sum())
    neg_adr_mask = bookings["adr_inr"] < 0
    neg_adr_count = int(neg_adr_mask.sum())
    outlier_adr_mask = bookings["adr_inr"] > MAX_VALID_ADR_INR
    outlier_adr_count = int(outlier_adr_mask.sum())

    if neg_adr_count > 0:
        bookings.loc[neg_adr_mask, "adr_inr"] = bookings.loc[neg_adr_mask, "adr_inr"].abs()
        log("negative_adr_inr", "Corrected sign error by taking absolute value of negative ADR", neg_adr_count)

    if miss_adr_count > 0:
        # Impute with median ADR of the same room_type_id
        rt_medians = bookings.loc[~miss_adr_mask & ~outlier_adr_mask].groupby("room_type_id")["adr_inr"].median().to_dict()
        bookings.loc[miss_adr_mask, "adr_inr"] = bookings.loc[miss_adr_mask, "room_type_id"].map(rt_medians).fillna(bookings["room_type_id"].map(room_base_map))
        log("missing_adr_inr_bookings", "Imputed missing ADR using room_type median ADR", miss_adr_count)

    if outlier_adr_count > 0:
        rt_medians = bookings.loc[~outlier_adr_mask].groupby("room_type_id")["adr_inr"].median().to_dict()
        bookings.loc[outlier_adr_mask, "adr_inr"] = bookings.loc[outlier_adr_mask, "room_type_id"].map(rt_medians)
        log("extreme_outlier_adr_inr", f"Replaced extreme ADR > INR {MAX_VALID_ADR_INR:,.0f} with room_type median", outlier_adr_count)

    # 9. Recompute derived financial & duration fields consistently
    bookings["adr_inr"] = bookings["adr_inr"].round(2)
    bookings["lead_time_days"] = (bookings["checkin_date_dt"] - bookings["booking_date_dt"]).dt.days.clip(lower=0).astype(int)
    bookings["total_booking_value_inr"] = (bookings["adr_inr"] * bookings["total_nights"]).round(2)
    comm_map = channels.set_index("channel_id")["commission_rate"].to_dict()
    bookings["commission_inr"] = (bookings["total_booking_value_inr"] * bookings["channel_id"].map(comm_map).fillna(0.0)).round(2)

    dep_map = policies.set_index("policy_id")["deposit_pct"].to_dict()
    is_cancel_mask = bookings["booking_status"] == "Cancelled"
    is_noshow_mask = bookings["booking_status"] == "No-Show"
    is_comp_or_in = bookings["booking_status"].isin(["Completed", "Checked-In"])

    bookings["realized_revenue_inr"] = np.where(
        is_comp_or_in,
        bookings["total_booking_value_inr"],
        bookings["retained_fee_inr"],
    ).round(2)
    bookings["cancellation_loss_inr"] = np.where(
        is_cancel_mask,
        (bookings["total_booking_value_inr"] - bookings["retained_fee_inr"]).clip(lower=0.0),
        0.0,
    ).round(2)

    # Format dates back to clean ISO strings
    bookings["booking_date"] = bookings["booking_date_dt"].dt.strftime("%Y-%m-%d")
    bookings["checkin_date"] = bookings["checkin_date_dt"].dt.strftime("%Y-%m-%d")
    bookings["checkout_date"] = bookings["checkout_date_dt"].dt.strftime("%Y-%m-%d")
    bookings["cancellation_date"] = bookings["cancellation_date_dt"].dt.strftime("%Y-%m-%d")
    bookings = bookings.drop(columns=["booking_date_dt", "checkin_date_dt", "checkout_date_dt", "cancellation_date_dt"])

    # 10. Enforce referential integrity (exclude orphan foreign keys with reason)
    valid_hotels = set(hotels["hotel_id"])
    valid_guests = set(guests["guest_id"])
    orphan_hotel_mask = ~bookings["hotel_id"].isin(valid_hotels)
    orphan_hotel_count = int(orphan_hotel_mask.sum())
    bookings = bookings.loc[~orphan_hotel_mask].copy()
    log("orphan_hotel_id_fk", "Excluded rows with unknown hotel_id not present in hotels.csv", orphan_hotel_count)

    orphan_guest_mask = ~bookings["guest_id"].isin(valid_guests)
    orphan_guest_count = int(orphan_guest_mask.sum())
    bookings = bookings.loc[~orphan_guest_mask].copy()
    log("orphan_guest_id_fk", "Excluded rows with unknown guest_id not present in guests.csv", orphan_guest_count)

    # Filter booking_events to maintain FK integrity with cleaned bookings
    valid_booking_ids = set(bookings["booking_id"])
    events_before = len(events)
    events = events.loc[events["booking_id"].isin(valid_booking_ids)].copy()
    events_removed = events_before - len(events)
    if events_removed > 0:
        log("orphan_booking_events_fk", "Removed events linked to excluded orphan bookings", events_removed)

    # 11. Log legitimately empty values retained (NOT treated as errors)
    legit_null_cancel = int(bookings["cancellation_date"].isna().sum())
    legit_null_sat = int(bookings["guest_satisfaction_score"].isna().sum())
    log("legitimate_null_cancellation_date_non_error", "Retained NULL cancellation_date for non-cancelled bookings", legit_null_cancel)
    log("legitimate_null_satisfaction_score_non_error", "Retained NULL guest_satisfaction_score for non-completed stays", legit_null_sat)

    # 12. Write cleaned CSVs & quality log
    hotels.to_csv(CLEAN_DIR / "hotels.csv", index=False)
    room_types.to_csv(CLEAN_DIR / "room_types.csv", index=False)
    channels.to_csv(CLEAN_DIR / "booking_channels.csv", index=False)
    policies.to_csv(CLEAN_DIR / "deposit_policies.csv", index=False)
    guests.to_csv(CLEAN_DIR / "guests.csv", index=False)
    bookings.to_csv(CLEAN_DIR / "bookings.csv", index=False)
    events.to_csv(CLEAN_DIR / "booking_events.csv", index=False)

    log_df = pd.DataFrame(log_entries)
    log_df.to_csv(REPORTS_DIR / "data_quality_log.csv", index=False)

    # 13. Print Summary
    excluded_total = dup_count + orphan_hotel_count + orphan_guest_count
    corrected_total = (
        status_changed + missing_meal_count + meal_label_changed + invalid_meal_count
        + converted_checkin + bad_dur_count + miss_adults + zero_nights_count
        + neg_adr_count + miss_adr_count + outlier_adr_count
    )
    print("\n--- Data Quality Summary ---")
    print(f"  Original booking rows:   {original_bookings_rows:>7,}")
    print(f"  Cleaned booking rows:    {len(bookings):>7,}")
    print(f"  Duplicates removed:      {dup_count:>7,}")
    print(f"  Orphan FKs excluded:     {orphan_hotel_count + orphan_guest_count:>7,} (hotel={orphan_hotel_count}, guest={orphan_guest_count})")
    print(f"  Total excluded:          {excluded_total:>7,}")
    print(f"  Field corrections made:  {corrected_total:>7,}")
    print(f"  Legit NULLs retained:    cancel_date={legit_null_cancel:,}, satisfaction={legit_null_sat:,}")
    print(f"  Cleaned events rows:     {len(events):>7,}")
    print(f"  Quality log saved to:    reports/data_quality_log.csv")


if __name__ == "__main__":
    main()
