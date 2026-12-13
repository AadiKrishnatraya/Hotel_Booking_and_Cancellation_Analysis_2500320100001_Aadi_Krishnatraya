# Synthetic Data Generator Logic — Hotel Booking and Cancellation Analysis

This document explains the mathematical, statistical, and business rules implemented in `scripts/generate_data.py` (`SEED = 42`).

## 1. Configuration Parameters

| Parameter | Value | Description |
| --- | --- | --- |
| `SEED` | `42` | Fixed random seed for NumPy (`np.random.default_rng`) and Python `random` |
| `N_HOTELS` | `12` | Properties across 6 Indian cities (2 properties per city) |
| `N_GUESTS` | `8,500` | Unique pseudonymized guest profiles |
| `N_BOOKINGS` | `15,000` | Target clean reservations before injecting quality defects |
| `CHECKIN_START` | `2024-01-01` | Start of 24-month check-in window |
| `CHECKIN_END` | `2025-12-31` | End of 24-month check-in window |

## 2. Dimension Table Generation

- **Hotels (`hotels.csv`):** 12 properties across Mumbai, New Delhi, Bengaluru, Goa, Jaipur, and Kochi, spanning `City`, `Resort`, `Business`, and `Boutique` types, 3–5 star ratings, and 45–240 rooms.
- **Room Types (`room_types.csv`):** 6 tiers (`Standard`, `Superior`, `Deluxe`, `Executive`, `Suite`, `Family Villa`) with base rates from ₹4,200 to ₹18,500.
- **Booking Channels (`booking_channels.csv`):** 6 channels with realistic commission rates:
  - Direct Website (0.0%), Mobile App (0.0%), Corporate Desk (2.0%), Travel Agent (10.0%), OTA - MakeMyTrip (16.0%), OTA - Booking.com (18.0%).
- **Deposit Policies (`deposit_policies.csv`):** 4 policies:
  - `POL01` Non-Refundable (100% deposit, non-refundable)
  - `POL02` Refundable - Free Cancel 48h (0% deposit, free cancel up to 48h before arrival)
  - `POL03` Refundable - Partial Deposit (25% deposit, 72h cancel window)
  - `POL04` Pay at Hotel (0% deposit, free cancel up to 24h)
- **Guests (`guests.csv`):** 8,500 guests with loyalty tier (`None` 52%, `Silver` 25%, `Gold` 16%, `Platinum` 7%), segment (`Leisure`, `Business`, `Family`, `Corporate`, `Group`), country mix (`India` 78%, international 22%), and correlated prior cancellations / completed stays.

## 3. Seasonality & Pricing Logic

- **Monthly Demand Weights:** Peak months (Jan, May, Jun, Nov, Dec) carry higher sampling weights; monsoon/off-peak months (Jul, Aug, Sep) carry lower weights.
- **ADR Calculation:**
  $$\text{ADR} = \text{base\_rate} \times \text{hotel\_multiplier} \times \text{season\_multiplier} \times \text{weekend\_multiplier} \times \text{meal\_addon} \times \mathcal{N}(1.0, 0.08)$$
  - `Resort` / `Boutique` properties get higher peak multipliers (+22% to +32%) in Nov–Jan and discounts (-12%) in Jul–Sep.
  - `Business` / `City` hotels see steadier year-round pricing with weekday demand dominance.
- **Length of Stay:** `Business` and `City` hotels skew toward 1–3 nights; `Resort` and `Boutique` hotels skew toward 3–6 nights.

## 4. Logistic Cancellation Probability Model

Cancellation probability $p_{\text{cancel}} = \sigma(\eta)$ where $\sigma(x) = \frac{1}{1 + e^{-x}}$ and the linear predictor $\eta$ combines 6 drivers plus Gaussian noise $\varepsilon \sim \mathcal{N}(0, 0.28)$:

1. **Intercept:** `-1.55` (targets an overall cancellation rate around **28%–33%**).
2. **Lead Time:**
   - `0–7 days`: `-0.65`
   - `8–30 days`: `-0.15`
   - `31–60 days`: `+0.25`
   - `61–120 days`: `+0.65`
   - `121+ days`: `+1.15`
3. **Deposit Policy:**
   - `Non-Refundable`: `-1.55`
   - `Partial Deposit`: `-0.35`
   - `Free Cancel 48h`: `+0.55`
   - `Pay at Hotel`: `+0.95`
4. **Booking Channel:**
   - `Corporate Desk`: `-0.60`, `Direct Website`: `-0.45`, `Mobile App`: `-0.35`
   - `Travel Agent`: `+0.10`, `OTA - MakeMyTrip`: `+0.45`, `OTA - Booking.com`: `+0.60`
5. **Guest History & Loyalty:**
   - `previous_cancellations`: `+0.38 * min(prev_cancel, 5)`
   - Loyalty: `Platinum` (`-0.55`), `Gold` (`-0.35`), `Silver` (`-0.10`), `None` (`+0.12`)
6. **Commitment Signals & Price Sensitivity:**
   - `special_requests`: `-0.28 * special_requests`
   - `parking_spaces > 0`: `-0.35`
   - Price premium (`adr_ratio > 1.25`): `+0.30`
   - Monsoon resort effect (`Resort` in Jul–Sep): `+0.35`

For non-cancelled bookings, a small realistic share (**~4.5%**) become `No-Show`, and stays arriving after `2025-12-20` include realistic `Checked-In` / `Confirmed` active bookings.

## 5. Revenue & Satisfaction Rules

- `total_booking_value_inr = adr_inr * total_nights`
- `retained_fee_inr`: `total_booking_value_inr * deposit_pct` for cancelled `Non-Refundable` or `Partial Deposit` bookings cancelled late; `0` for free cancellations.
- `realized_revenue_inr`: full value for `Completed` / `Checked-In`, `retained_fee_inr` for `Cancelled` / `No-Show`, and `total_booking_value_inr` for `Confirmed`? Wait — for cleaner revenue accounting, `Confirmed` (not yet checked out) has `realized_revenue_inr = 0` or `NULL`? Keeping `Confirmed` bookings with `realized_revenue_inr = 0` and `guest_satisfaction_score = NULL` is clean and unambiguous for accounting.
- `cancellation_loss_inr`: `total_booking_value_inr - retained_fee_inr` for `Cancelled` bookings; `0` otherwise.
- `guest_satisfaction_score`: Generated on 1.0–5.0 scale for `Completed` stays only (penalized slightly by `room_mismatch_flag == 1`). **Legitimately NULL** for `Cancelled`, `No-Show`, `Confirmed`, and `Checked-In` reservations.

## 6. Controlled Data-Quality Issue Injection

Ten distinct defect categories are injected into `data/raw/` and logged in `reports/injected_issues_manifest.csv`:
1. Exact duplicate rows in `bookings.csv` (180 rows)
2. Missing non-key values in `bookings.csv` (`meal_plan`, `adults`, `adr_inr`) and `guests.csv` (`country`, `city_tier`)
3. Inconsistent category labels (casing/whitespace/typos in `booking_status` and `meal_plan`)
4. Invalid categorical values (e.g., `UnknownX`, `INVALID_STATUS`)
5. Incorrect date formats (`DD/MM/YYYY`, `MM-DD-YYYY`, `DD Mon YYYY`)
6. End date earlier than start date / negative `lead_time_days`
7. Impossible numeric values (negative `adr_inr`, `total_nights = 0`, extreme outlier ADR > ₹150,000)
8. Orphan foreign keys (`hotel_id = 'HTL999'`, `guest_id = 'GST99999'`)
9. Inconsistent flag encodings (`Y`, `N`, `True`, `False`, `Yes`, `No`, `1`, `0` in `is_repeat_guest` and `is_cancelled`)
10. Legitimately empty values (`cancellation_date` null for non-cancelled; `guest_satisfaction_score` null for non-completed) — **tracked so cleaning preserves rather than flags them as errors**
