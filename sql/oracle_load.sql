-- =============================================================================
-- Oracle SQL Data Loading Script — Hotel Booking and Cancellation Analysis
-- Compatible with Oracle Database 19c / 21c / 23c
-- Populates DIM_DATE dynamically and documents SQL*Loader / SQL Developer load
-- =============================================================================

-- Step 1: Populate DIM_DATE spine (2023-01-01 through 2026-06-30)
INSERT INTO DIM_DATE (
    date_key, full_date, year_num, quarter_num, month_num,
    month_name, year_month, season_name, day_name, is_weekend
)
SELECT
    TO_NUMBER(TO_CHAR(dt, 'YYYYMMDD'))                           AS date_key,
    dt                                                           AS full_date,
    EXTRACT(YEAR FROM dt)                                        AS year_num,
    TO_NUMBER(TO_CHAR(dt, 'Q'))                                  AS quarter_num,
    EXTRACT(MONTH FROM dt)                                       AS month_num,
    TRIM(TO_CHAR(dt, 'Month'))                                   AS month_name,
    TO_CHAR(dt, 'YYYY-MM')                                       AS year_month,
    CASE
        WHEN EXTRACT(MONTH FROM dt) IN (1, 5, 6, 11, 12) THEN 'Peak'
        WHEN EXTRACT(MONTH FROM dt) IN (7, 8, 9)         THEN 'Monsoon/Off-Peak'
        ELSE 'Shoulder'
    END                                                          AS season_name,
    TRIM(TO_CHAR(dt, 'Day'))                                     AS day_name,
    CASE
        WHEN TO_CHAR(dt, 'DY', 'NLS_DATE_LANGUAGE=ENGLISH') IN ('FRI', 'SAT') THEN 1
        ELSE 0
    END                                                          AS is_weekend
FROM (
    SELECT DATE '2023-01-01' + LEVEL - 1 AS dt
    FROM DUAL
    CONNECT BY LEVEL <= (DATE '2026-06-30' - DATE '2023-01-01' + 1)
);

COMMIT;

-- Step 2: Load cleaned CSVs from data/clean/ in parent-before-child order:
--   1. hotels.csv           -> DIM_HOTEL
--   2. room_types.csv       -> DIM_ROOM_TYPE
--   3. booking_channels.csv -> DIM_CHANNEL
--   4. deposit_policies.csv -> DIM_POLICY
--   5. guests.csv           -> DIM_GUEST
--   6. bookings.csv         -> FACT_BOOKING (derive *_date_key using TO_NUMBER(TO_CHAR(dt,'YYYYMMDD')))
--   7. booking_events.csv   -> FACT_BOOKING_EVENT

-- Example SQL*Loader control template for DIM_HOTEL:
/*
LOAD DATA
INFILE 'data/clean/hotels.csv'
BADFILE 'hotels.bad'
DISCARDFILE 'hotels.dsc'
INTO TABLE DIM_HOTEL
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    hotel_id, hotel_name, city, state, region,
    hotel_type, star_rating, total_rooms, opened_year
)
*/

-- Example staging-to-FACT_BOOKING insert populating role-playing date keys:
/*
INSERT INTO FACT_BOOKING (
    booking_id, hotel_id, guest_id, room_type_id, assigned_room_type_id,
    channel_id, policy_id, booking_date_key, checkin_date_key,
    checkout_date_key, cancellation_date_key, booking_date, checkin_date,
    checkout_date, cancellation_date, lead_time_days, total_nights,
    weekend_nights, week_nights, adults, children, meal_plan,
    special_requests, parking_spaces, adr_inr, total_booking_value_inr,
    commission_inr, retained_fee_inr, realized_revenue_inr,
    cancellation_loss_inr, booking_status, is_cancelled, is_no_show,
    is_repeat_guest, room_mismatch_flag, guest_satisfaction_score
)
SELECT
    booking_id, hotel_id, guest_id, room_type_id, assigned_room_type_id,
    channel_id, policy_id,
    TO_NUMBER(TO_CHAR(TO_DATE(booking_date, 'YYYY-MM-DD'), 'YYYYMMDD')),
    TO_NUMBER(TO_CHAR(TO_DATE(checkin_date, 'YYYY-MM-DD'), 'YYYYMMDD')),
    TO_NUMBER(TO_CHAR(TO_DATE(checkout_date, 'YYYY-MM-DD'), 'YYYYMMDD')),
    CASE WHEN cancellation_date IS NOT NULL
         THEN TO_NUMBER(TO_CHAR(TO_DATE(cancellation_date, 'YYYY-MM-DD'), 'YYYYMMDD'))
         ELSE NULL
    END,
    TO_DATE(booking_date, 'YYYY-MM-DD'),
    TO_DATE(checkin_date, 'YYYY-MM-DD'),
    TO_DATE(checkout_date, 'YYYY-MM-DD'),
    CASE WHEN cancellation_date IS NOT NULL
         THEN TO_DATE(cancellation_date, 'YYYY-MM-DD')
         ELSE NULL
    END,
    lead_time_days, total_nights, weekend_nights, week_nights,
    adults, children, meal_plan, special_requests, parking_spaces,
    adr_inr, total_booking_value_inr, commission_inr, retained_fee_inr,
    realized_revenue_inr, cancellation_loss_inr, booking_status,
    is_cancelled, is_no_show, is_repeat_guest, room_mismatch_flag,
    guest_satisfaction_score
FROM STG_BOOKINGS;

COMMIT;
*/

-- Post-load row count validation check
SELECT 'DIM_HOTEL' AS table_name, COUNT(*) AS row_count FROM DIM_HOTEL
UNION ALL SELECT 'DIM_ROOM_TYPE', COUNT(*) FROM DIM_ROOM_TYPE
UNION ALL SELECT 'DIM_CHANNEL', COUNT(*) FROM DIM_CHANNEL
UNION ALL SELECT 'DIM_POLICY', COUNT(*) FROM DIM_POLICY
UNION ALL SELECT 'DIM_GUEST', COUNT(*) FROM DIM_GUEST
UNION ALL SELECT 'DIM_DATE', COUNT(*) FROM DIM_DATE
UNION ALL SELECT 'FACT_BOOKING', COUNT(*) FROM FACT_BOOKING
UNION ALL SELECT 'FACT_BOOKING_EVENT', COUNT(*) FROM FACT_BOOKING_EVENT;
