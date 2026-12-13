-- =============================================================================
-- Oracle SQL Analytical Queries (12 Queries)
-- Project: Hotel Booking and Cancellation Analysis
-- Compatible with Oracle Database 19c / 21c / 23c
-- Demonstrates: SELECT, WHERE, ORDER BY, GROUP BY, HAVING, JOIN, LEFT JOIN,
--               CASE WHEN, aggregates, subqueries, CTEs, RANK(), ROW_NUMBER(), LAG()
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Query 1: Booking volume and gross value by hotel type
-- Business Question: How are reservations and gross booking value distributed across hotel types?
-- Expected Columns: hotel_type, total_bookings, total_nights, gross_booking_value_inr, share_pct
-- -----------------------------------------------------------------------------
SELECT
    h.hotel_type,
    COUNT(f.booking_id)                                                       AS total_bookings,
    SUM(f.total_nights)                                                       AS total_nights,
    ROUND(SUM(f.total_booking_value_inr), 2)                                  AS gross_booking_value_inr,
    ROUND(COUNT(f.booking_id) * 100.0 / NULLIF(SUM(COUNT(f.booking_id)) OVER (), 0), 2) AS share_pct
FROM FACT_BOOKING f
JOIN DIM_HOTEL h ON f.hotel_id = h.hotel_id
GROUP BY h.hotel_type
ORDER BY total_bookings DESC;

-- -----------------------------------------------------------------------------
-- Query 2: Average and median ADR and lead time by guest segment
-- Business Question: What are the typical ADR and booking lead times for each guest segment?
-- Expected Columns: guest_segment, bookings, avg_adr_inr, median_adr_inr, avg_lead_time, median_lead_time
-- -----------------------------------------------------------------------------
SELECT
    g.guest_segment,
    COUNT(*)                                       AS bookings,
    ROUND(AVG(f.adr_inr), 2)                       AS avg_adr_inr,
    ROUND(MEDIAN(f.adr_inr), 2)                    AS median_adr_inr,
    ROUND(AVG(f.lead_time_days), 1)                AS avg_lead_time,
    ROUND(MEDIAN(f.lead_time_days), 1)             AS median_lead_time
FROM FACT_BOOKING f
JOIN DIM_GUEST g ON f.guest_id = g.guest_id
GROUP BY g.guest_segment
ORDER BY avg_adr_inr DESC;

-- -----------------------------------------------------------------------------
-- Query 3: Primary cancellation rate and revenue loss by deposit policy
-- Business Question: How strongly does deposit policy drive cancellations and lost revenue?
-- Expected Columns: policy_name, total_bookings, cancelled_count, cancellation_rate_pct, retained_fee_inr, cancel_loss_inr
-- -----------------------------------------------------------------------------
SELECT
    p.policy_name,
    COUNT(*)                                                                            AS total_bookings,
    SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END)                     AS cancelled_count,
    ROUND(SUM(CASE WHEN f.booking_status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0
          / NULLIF(COUNT(*), 0), 2)                                                     AS cancellation_rate_pct,
    ROUND(SUM(f.retained_fee_inr), 2)                                                   AS retained_fee_inr,
    ROUND(SUM(f.cancellation_loss_inr), 2)                                              AS cancel_loss_inr
FROM FACT_BOOKING f
JOIN DIM_POLICY p ON f.policy_id = p.policy_id
GROUP BY p.policy_name
ORDER BY cancellation_rate_pct DESC;

-- -----------------------------------------------------------------------------
-- Query 4: Monthly booking volume, ADR, and cancellation trend
-- Business Question: How do bookings, ADR, and cancellation rates trend month by month?
-- Expected Columns: year_month, season_name, total_bookings, cancelled_bookings, cancellation_rate_pct, avg_adr_inr
-- -----------------------------------------------------------------------------
SELECT
    d.year_month,
    d.season_name,
    COUNT(*)                                                                AS total_bookings,
    SUM(f.is_cancelled)                                                     AS cancelled_bookings,
    ROUND(SUM(f.is_cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)             AS cancellation_rate_pct,
    ROUND(SUM(f.total_booking_value_inr) / NULLIF(SUM(f.total_nights), 0), 2) AS avg_adr_inr
FROM FACT_BOOKING f
JOIN DIM_DATE d ON f.checkin_date_key = d.date_key
GROUP BY d.year_month, d.season_name
ORDER BY d.year_month;

-- -----------------------------------------------------------------------------
-- Query 5: Top and bottom properties ranked by cancellation rate overall & within region
-- Business Question: Which hotels have the highest and lowest cancellation rates?
-- Expected Columns: region, hotel_name, total_bookings, cancellation_rate_pct, overall_rank, region_rank
-- -----------------------------------------------------------------------------
WITH hotel_stats AS (
    SELECT
        h.region,
        h.hotel_name,
        COUNT(*)                                                    AS total_bookings,
        SUM(f.is_cancelled)                                         AS cancelled_bookings,
        ROUND(SUM(f.is_cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2) AS cancellation_rate_pct
    FROM FACT_BOOKING f
    JOIN DIM_HOTEL h ON f.hotel_id = h.hotel_id
    GROUP BY h.region, h.hotel_name
)
SELECT
    region,
    hotel_name,
    total_bookings,
    cancellation_rate_pct,
    RANK() OVER (ORDER BY cancellation_rate_pct DESC)                        AS overall_rank,
    ROW_NUMBER() OVER (PARTITION BY region ORDER BY cancellation_rate_pct DESC) AS region_rank
FROM hotel_stats
ORDER BY overall_rank;

-- -----------------------------------------------------------------------------
-- Query 6: Channel distribution with commission and Net ADR
-- Business Question: How do channels compare on volume, cancellation rate, commission, and net ADR?
-- Expected Columns: channel_name, channel_category, bookings, cancellation_rate_pct, gross_adr_inr, net_adr_inr, total_commission_inr
-- -----------------------------------------------------------------------------
SELECT
    c.channel_name,
    c.channel_category,
    COUNT(*)                                                                            AS bookings,
    ROUND(SUM(f.is_cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)                         AS cancellation_rate_pct,
    ROUND(SUM(f.total_booking_value_inr) / NULLIF(SUM(f.total_nights), 0), 2)           AS gross_adr_inr,
    ROUND((SUM(f.total_booking_value_inr) - SUM(f.commission_inr))
          / NULLIF(SUM(f.total_nights), 0), 2)                                          AS net_adr_inr,
    ROUND(SUM(f.commission_inr), 2)                                                     AS total_commission_inr
FROM FACT_BOOKING f
JOIN DIM_CHANNEL c ON f.channel_id = c.channel_id
GROUP BY c.channel_name, c.channel_category
ORDER BY bookings DESC;

-- -----------------------------------------------------------------------------
-- Query 7: Exception & status breakdown (including lifecycle event counts via LEFT JOIN)
-- Business Question: What is the reservation status mix and average number of tracked events per status?
-- Expected Columns: booking_status, bookings, share_pct, avg_events_per_booking
-- -----------------------------------------------------------------------------
SELECT
    f.booking_status,
    COUNT(DISTINCT f.booking_id)                                                            AS bookings,
    ROUND(COUNT(DISTINCT f.booking_id) * 100.0
          / NULLIF(SUM(COUNT(DISTINCT f.booking_id)) OVER (), 0), 2)                        AS share_pct,
    ROUND(COUNT(e.event_id) * 1.0 / NULLIF(COUNT(DISTINCT f.booking_id), 0), 2)             AS avg_events_per_booking
FROM FACT_BOOKING f
LEFT JOIN FACT_BOOKING_EVENT e ON f.booking_id = e.booking_id
GROUP BY f.booking_status
ORDER BY bookings DESC;

-- -----------------------------------------------------------------------------
-- Query 8: Guest satisfaction & room-mismatch impact (completed stays only)
-- Business Question: How does room upgrade/mismatch affect post-stay satisfaction by hotel type?
-- Expected Columns: hotel_type, room_mismatch_flag, completed_stays, avg_satisfaction
-- -----------------------------------------------------------------------------
SELECT
    h.hotel_type,
    f.room_mismatch_flag,
    COUNT(*)                                       AS completed_stays,
    ROUND(AVG(f.guest_satisfaction_score), 2)      AS avg_satisfaction
FROM FACT_BOOKING f
JOIN DIM_HOTEL h ON f.hotel_id = h.hotel_id
WHERE f.booking_status = 'Completed'
  AND f.guest_satisfaction_score IS NOT NULL
GROUP BY h.hotel_type, f.room_mismatch_flag
ORDER BY h.hotel_type, f.room_mismatch_flag;

-- -----------------------------------------------------------------------------
-- Query 9: Concentration (Pareto) analysis of cancellation revenue loss using CTE
-- Business Question: What share of total cancellation loss comes from the top 20% of properties?
-- Expected Columns: hotel_name, cancel_loss_inr, pct_of_total_loss, cumulative_loss_pct
-- -----------------------------------------------------------------------------
WITH hotel_loss AS (
    SELECT
        h.hotel_name,
        SUM(f.cancellation_loss_inr) AS cancel_loss_inr
    FROM FACT_BOOKING f
    JOIN DIM_HOTEL h ON f.hotel_id = h.hotel_id
    GROUP BY h.hotel_name
)
SELECT
    hotel_name,
    ROUND(cancel_loss_inr, 2)                                                               AS cancel_loss_inr,
    ROUND(cancel_loss_inr * 100.0 / NULLIF(SUM(cancel_loss_inr) OVER (), 0), 2)             AS pct_of_total_loss,
    ROUND(SUM(cancel_loss_inr) OVER (ORDER BY cancel_loss_inr DESC) * 100.0
          / NULLIF(SUM(cancel_loss_inr) OVER (), 0), 2)                                     AS cumulative_loss_pct
FROM hotel_loss
ORDER BY cancel_loss_inr DESC;

-- -----------------------------------------------------------------------------
-- Query 10: Month-over-month booking growth using LAG()
-- Business Question: What is the month-over-month percentage change in bookings and realized revenue?
-- Expected Columns: year_month, total_bookings, prev_month_bookings, mom_booking_growth_pct, realized_revenue_inr
-- -----------------------------------------------------------------------------
WITH monthly AS (
    SELECT
        d.year_month,
        COUNT(*)                         AS total_bookings,
        ROUND(SUM(f.realized_revenue_inr), 2) AS realized_revenue_inr
    FROM FACT_BOOKING f
    JOIN DIM_DATE d ON f.checkin_date_key = d.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    total_bookings,
    LAG(total_bookings) OVER (ORDER BY year_month)                                          AS prev_month_bookings,
    ROUND((total_bookings - LAG(total_bookings) OVER (ORDER BY year_month)) * 100.0
          / NULLIF(LAG(total_bookings) OVER (ORDER BY year_month), 0), 2)                   AS mom_booking_growth_pct,
    realized_revenue_inr
FROM monthly
ORDER BY year_month;

-- -----------------------------------------------------------------------------
-- Query 11: Cities with above-average cancellation rate (subquery)
-- Business Question: Which cities exceed the chain-wide average cancellation rate?
-- Expected Columns: city, total_bookings, cancellation_rate_pct
-- -----------------------------------------------------------------------------
SELECT
    h.city,
    COUNT(*)                                                    AS total_bookings,
    ROUND(SUM(f.is_cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2) AS cancellation_rate_pct
FROM FACT_BOOKING f
JOIN DIM_HOTEL h ON f.hotel_id = h.hotel_id
GROUP BY h.city
HAVING (SUM(f.is_cancelled) * 100.0 / NULLIF(COUNT(*), 0)) > (
    SELECT SUM(is_cancelled) * 100.0 / NULLIF(COUNT(*), 0)
    FROM FACT_BOOKING
)
ORDER BY cancellation_rate_pct DESC;

-- -----------------------------------------------------------------------------
-- Query 12: Lead-time bucket vs. cancellation risk (HAVING filter >= 100 bookings)
-- Business Question: How does cancellation probability escalate across booking lead-time buckets?
-- Expected Columns: lead_time_bucket, total_bookings, cancelled_bookings, cancellation_rate_pct, avg_lead_time_days
-- -----------------------------------------------------------------------------
SELECT
    CASE
        WHEN f.lead_time_days <= 7   THEN '01. 0-7 Days'
        WHEN f.lead_time_days <= 30  THEN '02. 8-30 Days'
        WHEN f.lead_time_days <= 60  THEN '03. 31-60 Days'
        WHEN f.lead_time_days <= 120 THEN '04. 61-120 Days'
        ELSE '05. 121+ Days'
    END                                                             AS lead_time_bucket,
    COUNT(*)                                                        AS total_bookings,
    SUM(f.is_cancelled)                                             AS cancelled_bookings,
    ROUND(SUM(f.is_cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)     AS cancellation_rate_pct,
    ROUND(AVG(f.lead_time_days), 1)                                 AS avg_lead_time_days
FROM FACT_BOOKING f
GROUP BY
    CASE
        WHEN f.lead_time_days <= 7   THEN '01. 0-7 Days'
        WHEN f.lead_time_days <= 30  THEN '02. 8-30 Days'
        WHEN f.lead_time_days <= 60  THEN '03. 31-60 Days'
        WHEN f.lead_time_days <= 120 THEN '04. 61-120 Days'
        ELSE '05. 121+ Days'
    END
HAVING COUNT(*) >= 100
ORDER BY lead_time_bucket;
