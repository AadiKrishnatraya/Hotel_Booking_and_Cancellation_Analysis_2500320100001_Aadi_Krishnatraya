# Problem Definition — Hotel Booking and Cancellation Analysis

## 1. Problem Statement (3 Sentences)

Meridian Grand Hospitality Group (MGH) operates 12 hotels across six Indian cities and experiences substantial revenue leakage and inventory uncertainty caused by reservation cancellations and guest no-shows. Because bookings arrive through diverse channels, deposit policies, and lead-time windows without a unified relational analytics pipeline, revenue managers cannot reliably pinpoint which segments drive cancellations or quantify net revenue lost after commissions and retained fees. This project builds an end-to-end, reproducible data analytics solution—spanning data generation, quality cleaning, Oracle SQL star-schema modeling, Python statistical analysis, Jupyter storytelling, Power BI specifications, and an interactive Streamlit dashboard—to turn raw booking records into actionable cancellation-reduction strategies.

---

## 2. Four Measurable Project Objectives

1. **Achieve 100% Reproducible Data Hygiene:** Generate a 7-table synthetic hospitality dataset (~15,000 bookings across 24 months) with controlled data-quality issues and build a Pandas cleaning pipeline that detects, documents, and resolves 100% of injected rule violations while preserving referential integrity and legitimately missing post-stay values.
2. **Deliver a Normalized Analytical Warehouse:** Design and script an Oracle SQL star schema (`FACT_BOOKING`, `FACT_BOOKING_EVENT`, and 6 dimensions including role-playing `DIM_DATE`) with primary keys, foreign keys, `CHECK` constraints, indexes, and at least 12 analytical queries covering aggregations, CTEs, subqueries, and window functions.
3. **Quantify Revenue Impact & Risk Drivers:** Compute 12 documented hospitality KPIs (cancellation rate, no-show rate, ADR, realized revenue, cancellation loss, loss rate, lead time, ALOS, repeat share, satisfaction) and produce at least 6 publication-ready visualizations plus a lead-time, channel, and policy driver analysis.
4. **Enable Interactive Decision Support:** Deliver an end-to-end executed Jupyter Notebook, Power BI dashboard specifications with DAX measures, and a fully functional Streamlit web dashboard with dynamic filters that update all KPIs, charts, insights, and CSV exports without error.

---

## 3. Five Business Questions

1. **Volume & Status Mix:** How many total reservations were received across the 24-month period, and how are they distributed across `Completed`, `Cancelled`, `No-Show`, `Confirmed`, and `Checked-In` statuses?
2. **Primary Rate & Segment Comparison:** How do cancellation rates, no-show rates, and net revenue loss rates differ across booking channels, deposit policies, and hotel types?
3. **Trend & Seasonality Over Time:** How do monthly booking volumes, ADR (INR), and cancellation rates evolve across Peak, Shoulder, and Monsoon/Off-Peak seasons?
4. **Drivers & Relationships:** What is the relationship between booking lead time, deposit policy, prior guest cancellations, special requests, and cancellation probability?
5. **Top & Bottom Performers:** Which individual hotel properties and city markets rank highest and lowest in cancellation rate, realized revenue, and guest satisfaction?

---

## 4. Project Scope and Limitations

### Scope
- **Time Window:** Check-in dates spanning 24 full months (`2024-01-01` through `2025-12-31`), with booking dates beginning in `2023-07-01` to capture long lead times.
- **Entities:** 12 hotel properties, 6 room types, 6 booking channels, 4 deposit policies, ~8,500 pseudonymized guests, ~15,000 bookings, and lifecycle event logs.
- **Tooling:** Python (Pandas, NumPy, Matplotlib, Seaborn, Plotly, scikit-learn), Oracle SQL DDL/DML/Views/Queries, Jupyter Notebook, Power BI documentation & DAX, Streamlit web application, and Git/GitHub structure.

### Limitations
- **Synthetic Data:** Generated via a seeded statistical simulation; findings reflect programmed relationships and noise, not audited real-world hotel financials.
- **No External Competitor Pricing:** Market-wide competitor rates, airline disruptions, local holidays, and macroeconomic shocks are not explicitly modeled.
- **Static Inventory Capacity:** Room-night occupancy/RevPAR calculations are approximated using property `total_rooms` and do not model dynamic daily room blocks or maintenance closures.
- **Local Power BI Availability:** Power BI Desktop is not available in this macOS environment; complete Power BI-ready exports, DAX measures, schema docs, and build instructions are provided instead of a binary `.pbix` file.

---

## 5. Measurable KPIs (Formulas, Numerators, Denominators, Periods)

All rate calculations guard against division by zero (`NULLIF(denominator, 0)` in SQL; explicit zero checks in Python/DAX). Counts and rates are always reported separately.

| KPI | Type | Formula | Numerator | Denominator | Period |
| --- | --- | --- | --- | --- | --- |
| Total Bookings | Count | `COUNT(booking_id)` | Valid bookings | — | Selected period |
| Cancelled Bookings | Count | `COUNT(booking_id)` where `Cancelled` | Cancelled bookings | — | Selected period |
| Cancellation Rate (%) | Rate | `Cancelled / Total * 100` | Count `booking_status = 'Cancelled'` | Total valid bookings | Selected period |
| No-Show Rate (%) | Rate | `No-Shows / Total * 100` | Count `booking_status = 'No-Show'` | Total valid bookings | Selected period |
| Completion Rate (%) | Rate | `Completed / Total * 100` | Count `booking_status = 'Completed'` | Total valid bookings | Selected period |
| ADR (INR) | Average | `Gross Room Revenue / Total Nights` | `SUM(adr_inr * total_nights)` | `SUM(total_nights)` (where `> 0`) | Selected period |
| Net ADR (INR) | Average | `(Gross Room Rev - Commission) / Nights` | `SUM(gross_rev * (1 - commission_rate))` | `SUM(total_nights)` (where `> 0`) | Selected period |
| Realized Revenue (INR) | Sum | `SUM(realized_revenue_inr)` | Earned + retained non-refundable revenue | — | Selected period |
| Cancellation Loss (INR) | Sum | `SUM(cancellation_loss_inr)` | Unrecovered value of cancelled bookings | — | Selected period |
| Revenue Loss Rate (%) | Rate | `Cancellation Loss / Gross Value * 100` | `SUM(cancellation_loss_inr)` | `SUM(total_booking_value_inr)` | Selected period |
| Avg / Median Lead Time | Center | `AVG(lead_time_days)`, `MEDIAN(...)` | Valid lead time days | Count of valid records | Selected period |
| Avg Length of Stay (ALOS) | Average | `SUM(total_nights) / COUNT(bookings)` | Total nights booked | Total valid bookings | Selected period |
| Repeat Guest Share (%) | Rate | `Repeat Bookings / Total * 100` | Count `is_repeat_guest = 1` | Total valid bookings | Selected period |
| Avg Satisfaction Score | Average | `AVG(guest_satisfaction_score)` | Non-null post-stay scores (1–5) | Completed stays with score | Completed stays |
