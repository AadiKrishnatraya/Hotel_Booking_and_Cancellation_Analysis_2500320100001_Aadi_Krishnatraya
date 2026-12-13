-- =============================================================================
-- Oracle SQL Reporting Views — Hotel Booking and Cancellation Analysis
-- Compatible with Oracle Database 19c / 21c / 23c
-- =============================================================================

-- View 1: Denormalized analytical booking view for BI tools & ad-hoc queries
CREATE OR REPLACE VIEW VW_BOOKING_ANALYTICS AS
SELECT
    f.booking_id,
    f.booking_date,
    f.checkin_date,
    f.checkout_date,
    f.cancellation_date,
    d.year_num                              AS checkin_year,
    d.quarter_num                           AS checkin_quarter,
    d.month_num                             AS checkin_month,
    d.month_name                            AS checkin_month_name,
    d.year_month                            AS checkin_year_month,
    d.season_name                           AS checkin_season,
    h.hotel_id,
    h.hotel_name,
    h.city,
    h.region,
    h.hotel_type,
    h.star_rating,
    r.room_type_name                        AS reserved_room_type,
    ra.room_type_name                       AS assigned_room_type,
    c.channel_name,
    c.channel_category,
    c.commission_rate,
    p.policy_name,
    p.is_refundable,
    p.deposit_pct,
    g.loyalty_tier,
    g.guest_segment,
    g.country,
    g.city_tier,
    g.previous_cancellations,
    CASE
        WHEN f.lead_time_days <= 7   THEN '01. 0-7 Days'
        WHEN f.lead_time_days <= 30  THEN '02. 8-30 Days'
        WHEN f.lead_time_days <= 60  THEN '03. 31-60 Days'
        WHEN f.lead_time_days <= 120 THEN '04. 61-120 Days'
        ELSE '05. 121+ Days'
    END                                     AS lead_time_bucket,
    f.lead_time_days,
    f.total_nights,
    f.weekend_nights,
    f.week_nights,
    f.adults,
    f.children,
    f.meal_plan,
    f.special_requests,
    f.parking_spaces,
    f.adr_inr,
    f.total_booking_value_inr,
    f.commission_inr,
    f.retained_fee_inr,
    f.realized_revenue_inr,
    f.cancellation_loss_inr,
    f.booking_status,
    f.is_cancelled,
    f.is_no_show,
    f.is_repeat_guest,
    f.room_mismatch_flag,
    f.guest_satisfaction_score
FROM FACT_BOOKING f
JOIN DIM_HOTEL h      ON f.hotel_id = h.hotel_id
JOIN DIM_GUEST g      ON f.guest_id = g.guest_id
JOIN DIM_ROOM_TYPE r  ON f.room_type_id = r.room_type_id
JOIN DIM_ROOM_TYPE ra ON f.assigned_room_type_id = ra.room_type_id
JOIN DIM_CHANNEL c    ON f.channel_id = c.channel_id
JOIN DIM_POLICY p     ON f.policy_id = p.policy_id
JOIN DIM_DATE d       ON f.checkin_date_key = d.date_key;

-- View 2: Monthly KPI summary view
CREATE OR REPLACE VIEW VW_MONTHLY_KPI_SUMMARY AS
SELECT
    checkin_year_month,
    checkin_season,
    COUNT(*)                                                                AS total_bookings,
    SUM(is_cancelled)                                                       AS cancelled_bookings,
    ROUND(SUM(is_cancelled) * 100.0 / NULLIF(COUNT(*), 0), 2)               AS cancellation_rate_pct,
    SUM(is_no_show)                                                         AS no_show_bookings,
    ROUND(SUM(total_booking_value_inr) / NULLIF(SUM(total_nights), 0), 2)   AS adr_inr,
    SUM(realized_revenue_inr)                                               AS realized_revenue_inr,
    SUM(cancellation_loss_inr)                                              AS cancellation_loss_inr,
    ROUND(AVG(guest_satisfaction_score), 2)                                 AS avg_satisfaction
FROM VW_BOOKING_ANALYTICS
GROUP BY checkin_year_month, checkin_season;
