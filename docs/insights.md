# Insights and Business Recommendations — Hotel Booking and Cancellation Analysis

> **Synthetic Data Disclosure:** All figures below are computed directly from the cleaned synthetic dataset (`data/clean/`, `SEED = 42`, `reports/kpis.json`) for the fictional **Meridian Grand Hospitality Group (MGH)**. These findings describe modeled relationships built into the data generator, **not** real-world audited hotel performance.

---

## 1. Key Data-Driven Findings

1. **Significant Revenue Leakage from Cancellations:** Out of **14,945** valid reservations between `2024-01-01` and `2025-12-31`, **4,167** were cancelled (**27.88%** cancellation rate) and **499** were no-shows (**3.34%**). While realized revenue totaled **₹246,919,603.29** (₹24.69 Cr), unrecovered cancellation loss reached **₹102,097,501.92** (₹10.21 Cr)—representing **28.42%** of gross scheduled booking value (**₹359,185,882.25**).
2. **Deposit Policy Is the Strongest Controllable Lever:** Cancellation rates vary more than **8×** across policies—from **5.29%** (`Non-Refundable`) and **16.21%** (`Refundable - Partial Deposit`) to **32.43%** (`Refundable - Free Cancel 48h`) and **42.51%** (`Pay at Hotel`). Retained fees recovered only **₹8,779,938.91** (~7.9% of cancelled value before fee retention).
3. **Third-Party OTAs Combine High Churn and High Commission Drag:** `OTA - Booking.com` is the largest single channel (**23.82%** share) yet has the highest cancellation rate (**43.15%**), followed by `OTA - MakeMyTrip` (**38.05%**). By contrast, `Corporate Desk` (**13.56%**), `Direct Website` (**15.79%**), and `Mobile App` (**18.10%**) cancel at less than half the OTA rate. Total channel commissions (**₹30,960,797.57**) compress ADR from **₹9,207.77** gross to **₹8,414.09** net (**−8.6%**).
4. **Long Lead Times Sharply Amplify Cancellation Risk:** Bookings average **39.6 days** of lead time (median **31.0 days**). Cancellation rates climb steadily across every lead-time bucket: **15.46%** (`0–7 Days`), **23.06%** (`8–30 Days`), **29.05%** (`31–60 Days`), **40.54%** (`61–120 Days`), and **45.90%** (`121+ Days`).
5. **Property-Level Spread and Strong Completed-Stay Satisfaction:** Cancellation rates span nearly 9 percentage points across the 12 properties—from **25.07%** at `Meridian Pink City Residency` to **34.06%** at `Meridian Backwater Resort` (reflecting seasonal resort cancellations). Among the **10,106** completed stays, post-stay satisfaction averaged **4.31 / 5.0**, and **56.23%** of all reservations came from repeat guests.
6. **Optional Stretch Baseline Classifier:** A class-balanced Logistic Regression model achieved **ROC-AUC = 0.765**, **Recall = 0.726**, **Precision = 0.455**, and **F1 = 0.560** on held-out synthetic bookings. *(Used strictly to summarize feature associations; must never be used to deny or discriminate against individual guests.)*

---

## 2. Five Practical Business Recommendations

1. **Introduce Tiered Partial Deposits for Long-Lead Flexible Bookings:** Move `Pay at Hotel` and `Free Cancel 48h` bookings placed **>60 days before arrival** to a **25% refundable partial deposit**, mirroring the policy tier where cancellation rate drops from **42.51%** to **16.21%**.
2. **Shift Demand Toward Direct Channels (`Direct Website` & `Mobile App`):** Direct channels deliver 0% commission and **15.79%–18.10%** cancellation rates vs. **38.05%–43.15%** on OTAs. Offer member-only perks (e.g., complimentary breakfast or early check-in) to convert comparison shoppers.
3. **Deploy Automated Confirmation Cadences:** Trigger 7-day and 48-hour pre-arrival reconfirmation prompts for high-lead (`61+ day`) and `Pay at Hotel` reservations so likely cancellations release room inventory early enough to resell.
4. **Replace Flat Overbooking with Segment-Aware Buffers:** Calibrate daily overbooking buffers by hotel type (`Resort` vs. `City`), season (`Monsoon/Off-Peak` vs. `Peak`), and channel mix rather than applying a uniform buffer across properties.
5. **Promote Non-Refundable Early-Bird Packages During Peak Months:** In high-demand months (e.g., December `2025-12`, up **+9.13%** MoM vs. November), offer modest discounts on `Non-Refundable` (`5.29%` cancel rate) advance purchases to lock in guaranteed occupancy.

---

## 3. Three Operational Improvements

1. **Automated Data-Quality Gate Before Reporting:** Run `scripts/clean_data.py` as a scheduled pre-load check so duplicate `booking_id`s (180 injected), orphan foreign keys (55 injected), malformed dates (150 injected), and impossible numeric values never corrupt BI dashboards.
2. **Centralized Role-Playing Star Schema:** Standardize KPI formulas inside Oracle SQL views (`VW_BOOKING_ANALYTICS`, `VW_MONTHLY_KPI_SUMMARY`) and Power BI DAX measures so revenue managers and executives always reconcile on the exact same ADR, cancellation rate, and revenue loss definitions.
3. **Unified Inventory & Upgrade Alerts:** Track `room_mismatch_flag` inside `FACT_BOOKING` and `FACT_BOOKING_EVENT` to minimize unplanned downgrades that drag guest satisfaction below the **4.31 / 5.0** chain baseline.

---

## 4. Three Limitations

1. **Synthetic Data Boundary:** Findings reflect seeded simulation rules and random noise (`SEED = 42`), not empirical hotel PMS data; real-world magnitudes must be validated against live property records before changing deposit policies.
2. **Unmodeled External Shocks:** Competitor dynamic pricing, flight disruptions, weather events, and festival calendars are not included in the current schema.
3. **Static Room Capacity & No Dynamic RevPAR:** `hotels.csv` records static `total_rooms` without daily out-of-order maintenance blocks or group room-block holds, so occupancy/RevPAR cannot be modeled precisely at the daily room-night level.
