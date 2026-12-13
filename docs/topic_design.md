# Topic Intake and Domain Design — Hotel Booking and Cancellation Analysis

> **Note on Appendix A:** Appendix A was not included with the prompt. This design follows standard **Hospitality & Revenue Management** analytics conventions and explicitly documents all domain assumptions below.

---

## 1. Fictional Organization and Context

**Meridian Grand Hospitality Group (MGH)** is a fictional mid-to-upscale hotel chain operating **12 properties** across **6 Indian cities** (Mumbai, New Delhi, Bengaluru, Goa, Jaipur, and Kochi) spanning four property types: City Hotel, Resort Hotel, Business Hotel, and Boutique Hotel.

Like most hospitality operators, MGH faces significant revenue leakage from booking cancellations and no-shows—especially through third-party Online Travel Agencies (OTAs) and flexible *Pay at Hotel* policies. Revenue managers need a reliable, reproducible analytics system to measure cancellation rates, quantify lost revenue, identify high-risk booking segments, and optimize overbooking, deposit, and channel strategies.

---

## 2. Primary Entity and Fact Grain

- **Primary Entity:** Hotel Reservation (`booking_id`).
- **Main Fact Grain (`bookings` / `FACT_BOOKING`):** One row represents **one unique hotel reservation** placed by a guest at a specific property for a specific check-in date, check-out date, and room type.
- **Secondary Event Grain (`booking_events` / `FACT_BOOKING_EVENT`):** One row represents **one reservation lifecycle event** (e.g., Created, Modified, Room Upgraded, Check-In, Check-Out, Cancelled, Refund Issued, No-Show) linked to a `booking_id`.

---

## 3. Outcomes to Analyze

| Outcome Column | Type | Meaning |
| --- | --- | --- |
| `booking_status` | Categorical | Final reservation state: `Completed`, `Cancelled`, `No-Show`, `Confirmed`, `Checked-In` |
| `is_cancelled` | Binary (`0`/`1`) | Primary outcome flag (`1` = Cancelled, `0` = Not Cancelled) |
| `adr_inr` | Numeric | Average Daily Rate in INR (room revenue per booked night) |
| `total_booking_value_inr` | Numeric | Scheduled gross booking value (`adr_inr * total_nights`) |
| `realized_revenue_inr` | Numeric | Actual revenue recognized (zero for cancelled/no-show unless non-refundable fee retained) |
| `cancellation_loss_inr` | Numeric | Net revenue lost due to cancellation (`total_booking_value_inr - retained_fee_inr`) |
| `lead_time_days` | Integer | Days between `booking_date` and `checkin_date` |
| `guest_satisfaction_score` | Numeric (1.0–5.0) | Post-stay rating (**legitimately null** for cancelled, no-show, or active bookings) |

---

## 4. Interconnected Relational Schema (7 Tables)

| # | CSV File | Star Schema Table | Role | Primary Key | Foreign Keys | Approx. Rows |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `bookings.csv` | `FACT_BOOKING` | Main Fact | `booking_id` | `hotel_id`, `guest_id`, `room_type_id`, `channel_id`, `policy_id` | ~15,000 |
| 2 | `hotels.csv` | `DIM_HOTEL` | Dimension | `hotel_id` | — | 12 |
| 3 | `guests.csv` | `DIM_GUEST` | Dimension | `guest_id` | — | ~8,500 |
| 4 | `room_types.csv` | `DIM_ROOM_TYPE` | Dimension | `room_type_id` | — | 6 |
| 5 | `booking_channels.csv` | `DIM_CHANNEL` | Dimension | `channel_id` | — | 6 |
| 6 | `deposit_policies.csv` | `DIM_POLICY` | Dimension | `policy_id` | — | 4 |
| 7 | `booking_events.csv` | `FACT_BOOKING_EVENT` | Secondary Event Fact | `event_id` | `booking_id` | ~30,000+ |

*(In Oracle SQL and Power BI, `DIM_DATE` is added as a role-playing date dimension linked to `booking_date`, `checkin_date`, `checkout_date`, and `cancellation_date`.)*

---

## 5. Slicing Dimensions

- **Time:** Year, Quarter, Month, Day of Week, Season (`Peak`, `Shoulder`, `Monsoon/Off-Peak`), Weekend vs. Weekday arrival.
- **Category:** Hotel Type (`City`, `Resort`, `Business`, `Boutique`), Room Type (`Standard` to `Family Villa`), Meal Plan (`Room Only`, `BB`, `HB`, `FB`).
- **Geography & Channel:** City, Region (`North`, `South`, `West`), Booking Channel (`Direct Website`, `Mobile App`, `OTA - Booking.com`, `OTA - MakeMyTrip`, `Corporate Desk`, `Travel Agent`).
- **Segment:** Guest Segment (`Leisure`, `Business`, `Family`, `Group`, `Corporate`), Loyalty Tier (`None`, `Silver`, `Gold`, `Platinum`), Deposit Policy.
- **People / Account:** Repeat vs. First-Time Guest status, Loyalty cohort, `booking_team` (channel desk handling the reservation).

---

## 6. Realistic Outcome Drivers and Seasonality

Cancellation probability is generated using a logistic (sigmoid) probability model combining six domain drivers plus random noise (not deterministic rules):

1. **Lead Time:** Bookings made >60 and >120 days before arrival have a sharply higher cancellation odds ratio than last-minute bookings (0–7 days).
2. **Deposit / Cancellation Policy:** `Pay at Hotel` and `Refundable - Free Cancel 48h` drive much higher cancellations than `Non-Refundable` and `Refundable - Partial Deposit`.
3. **Booking Channel:** Third-party OTAs (`OTA - Booking.com`, `OTA - MakeMyTrip`) exhibit higher cancellation propensity due to comparison shopping than `Direct Website`, `Mobile App`, and `Corporate Desk`.
4. **Guest History & Loyalty:** Guests with prior cancellations and `None`/`Silver` tiers cancel more frequently than `Gold`/`Platinum` repeat guests.
5. **Special Requests & Parking:** Bookings with special requests (e.g., crib, late check-in, high floor) or reserved parking signal higher intent and substantially lower cancellation odds.
6. **Price Sensitivity (ADR vs. Base Rate):** Bookings priced well above the room's seasonal base rate carry a modest upward cancellation nudge.

**Seasonality:**
- **Peak (Nov–Jan, May–Jun):** Higher booking volume and higher ADR multipliers (+15% to +35% for Resort/Leisure properties).
- **Shoulder (Feb–Apr, Oct):** Balanced occupancy and ADR.
- **Off-Peak / Monsoon (Jul–Sep):** Lower demand, discounted ADR, and elevated cancellation rates at Resort properties (Goa, Kochi).
- **Business vs. Leisure Pattern:** Business/City hotels skew toward shorter weekday stays (1–3 nights); Resort/Boutique hotels skew toward longer weekend stays (3–6 nights).

---

## 7. Key Performance Indicators (KPIs)

| # | KPI Name | Formula | Numerator | Denominator | Period |
| --- | --- | --- | --- | --- | --- |
| 1 | Total Bookings | `COUNT(booking_id)` | Total valid reservations | — | Selected period |
| 2 | Cancellation Rate (%) | `(Cancelled / Total) * 100` | Count where `booking_status = 'Cancelled'` | Total valid bookings | Selected period |
| 3 | No-Show Rate (%) | `(No-Shows / Total) * 100` | Count where `booking_status = 'No-Show'` | Total valid bookings | Selected period |
| 4 | Completion Rate (%) | `(Completed / Total) * 100` | Count where `booking_status = 'Completed'` | Total valid bookings | Selected period |
| 5 | Average Daily Rate (ADR) | `SUM(adr_inr * total_nights) / SUM(total_nights)` | Gross room revenue on booked stays | Total booked nights (>0) | Selected period |
| 6 | Realized Revenue (INR) | `SUM(realized_revenue_inr)` | Net revenue retained/earned | — | Selected period |
| 7 | Cancellation Revenue Loss (INR) | `SUM(cancellation_loss_inr)` | Unrecovered value of cancelled bookings | — | Selected period |
| 8 | Revenue Loss Rate (%) | `(Cancellation Loss / Gross Booking Value) * 100` | Total `cancellation_loss_inr` | Total `total_booking_value_inr` | Selected period |
| 9 | Avg / Median Lead Time (Days) | `AVG(lead_time_days)`, `MEDIAN(lead_time_days)` | Sum / middle of valid lead times | Bookings with valid `lead_time_days` | Selected period |
| 10 | Avg Length of Stay (ALOS) | `SUM(total_nights) / COUNT(booking_id)` | Total booked nights | Total valid bookings | Selected period |
| 11 | Repeat Guest Share (%) | `(Repeat Bookings / Total) * 100` | Count where `is_repeat_guest = 1` | Total valid bookings | Selected period |
| 12 | Avg Guest Satisfaction | `AVG(guest_satisfaction_score)` | Sum of non-null post-stay scores | Count of completed stays with scores | Completed stays |

---

## 8. Topic-Specific Analytical Techniques

In alignment with hospitality revenue-management best practices (assumed in place of Appendix A):
- **Lead-Time Bucket Analysis:** Binning lead time into `0–7`, `8–30`, `31–60`, `61–120`, and `121+` days to expose booking-curve risk.
- **Channel Commission & Net ADR Analysis:** Comparing gross ADR vs. net ADR after OTA commission fees.
- **Cancellation Timing Window Analysis:** Examining `cancellation_days_before` to quantify last-minute (<48h) vs. early cancellations.
- **Room Upgrade / Mismatch Analysis:** Comparing `reserved_room_type` vs. `assigned_room_type` impact on satisfaction.
- **Pareto / Concentration Analysis:** Identifying share of cancellations and revenue loss driven by top hotels or channels.
- **Optional Stretch — Baseline Cancellation Classifier:** A scikit-learn logistic regression / random forest model handling class imbalance, evaluated with precision, recall, F1, and ROC-AUC, purely describing synthetic-data associations.

---

## 9. Data-Source Decision

Three public datasets were researched and verified (see `README.md` / `docs/SRS.md` for full details):
1. *Hotel Booking Demand Datasets* (António, de Almeida & Nunes, 2019, *Data in Brief*, CC BY 4.0, 119,390 rows).
2. *Hotel Reservations Dataset* (Kaggle mirror / Ahsan Raza, 36,275 rows, 19 columns, CC BY 4.0 reported on mirror).
3. *Inside Airbnb* Open Data (`listings.csv` & `calendar.csv`, CC BY 4.0).

**Decision:** Use a **reproducible synthetic dataset** generated by `scripts/generate_data.py` with a fixed random seed (`SEED = 42`).  
**Reason:** This academic project specifically requires (a) **7 normalized interconnected relational tables** (public datasets are flat single-table CSVs), (b) **controlled, manifest-tracked data-quality defects** across at least 8 defect types for verifiable Python cleaning, (c) **Indian hospitality context (INR)** with explicit policy/channel commission tables, and (d) **100% offline reproducibility** without redistributing large third-party files.

---

## 10. Ethics and Privacy Notes

- **Zero Real PII:** All guest records use pseudonymized surrogate keys (`GST00001`–`GST08500`). No real names, phone numbers, emails, passport numbers, or payment card details are generated or stored.
- **Synthetic Data Disclosure:** All findings, dashboards, and notebooks clearly state that the data is **synthetic** and describes modeled relationships rather than real hotel performance.
- **Fairness & Decision Boundaries:** Predictive cancellation modeling (if used) is strictly for aggregate revenue-management insights (e.g., overbooking buffers, deposit rules) and must **never** be used to deny bookings or discriminate against individual guests.
