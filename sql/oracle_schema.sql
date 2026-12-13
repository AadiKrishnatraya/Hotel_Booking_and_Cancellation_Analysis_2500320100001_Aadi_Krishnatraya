-- =============================================================================
-- Oracle SQL Star Schema DDL — Hotel Booking and Cancellation Analysis
-- Compatible with Oracle Database 19c / 21c / 23c
-- Organization: Meridian Grand Hospitality Group (MGH)
-- =============================================================================

-- Optional cleanup (uncomment when rebuilding from scratch)
-- DROP TABLE FACT_BOOKING_EVENT CASCADE CONSTRAINTS;
-- DROP TABLE FACT_BOOKING CASCADE CONSTRAINTS;
-- DROP TABLE DIM_DATE CASCADE CONSTRAINTS;
-- DROP TABLE DIM_POLICY CASCADE CONSTRAINTS;
-- DROP TABLE DIM_CHANNEL CASCADE CONSTRAINTS;
-- DROP TABLE DIM_ROOM_TYPE CASCADE CONSTRAINTS;
-- DROP TABLE DIM_GUEST CASCADE CONSTRAINTS;
-- DROP TABLE DIM_HOTEL CASCADE CONSTRAINTS;

-- 1. DIM_HOTEL
CREATE TABLE DIM_HOTEL (
    hotel_id        VARCHAR2(10)   NOT NULL,
    hotel_name      VARCHAR2(100)  NOT NULL,
    city            VARCHAR2(50)   NOT NULL,
    state           VARCHAR2(50)   NOT NULL,
    region          VARCHAR2(20)   NOT NULL,
    hotel_type      VARCHAR2(20)   NOT NULL,
    star_rating     NUMBER(1)      NOT NULL,
    total_rooms     NUMBER(4)      NOT NULL,
    opened_year     NUMBER(4)      NOT NULL,
    CONSTRAINT pk_dim_hotel PRIMARY KEY (hotel_id),
    CONSTRAINT chk_hotel_region CHECK (region IN ('North', 'South', 'West', 'East')),
    CONSTRAINT chk_hotel_type CHECK (hotel_type IN ('City', 'Resort', 'Business', 'Boutique')),
    CONSTRAINT chk_hotel_star CHECK (star_rating BETWEEN 1 AND 5),
    CONSTRAINT chk_hotel_rooms CHECK (total_rooms > 0),
    CONSTRAINT chk_hotel_opened CHECK (opened_year BETWEEN 1990 AND 2026)
);

-- 2. DIM_ROOM_TYPE (role-playing: reserved & assigned room)
CREATE TABLE DIM_ROOM_TYPE (
    room_type_id    VARCHAR2(10)   NOT NULL,
    room_type_name  VARCHAR2(50)   NOT NULL,
    room_tier       NUMBER(1)      NOT NULL,
    base_rate_inr   NUMBER(10, 2)  NOT NULL,
    max_occupancy   NUMBER(2)      NOT NULL,
    room_size_sqm   NUMBER(4)      NOT NULL,
    CONSTRAINT pk_dim_room_type PRIMARY KEY (room_type_id),
    CONSTRAINT uq_room_type_name UNIQUE (room_type_name),
    CONSTRAINT chk_room_tier CHECK (room_tier BETWEEN 1 AND 6),
    CONSTRAINT chk_room_base_rate CHECK (base_rate_inr > 0),
    CONSTRAINT chk_room_occ CHECK (max_occupancy BETWEEN 1 AND 8)
);

-- 3. DIM_CHANNEL
CREATE TABLE DIM_CHANNEL (
    channel_id        VARCHAR2(10)  NOT NULL,
    channel_name      VARCHAR2(60)  NOT NULL,
    channel_category  VARCHAR2(30)  NOT NULL,
    commission_rate   NUMBER(5, 4)  NOT NULL,
    booking_team      VARCHAR2(40)  NOT NULL,
    CONSTRAINT pk_dim_channel PRIMARY KEY (channel_id),
    CONSTRAINT uq_channel_name UNIQUE (channel_name),
    CONSTRAINT chk_channel_cat CHECK (channel_category IN ('Direct', 'OTA', 'Corporate', 'Partner')),
    CONSTRAINT chk_channel_comm CHECK (commission_rate BETWEEN 0 AND 0.50)
);

-- 4. DIM_POLICY
CREATE TABLE DIM_POLICY (
    policy_id               VARCHAR2(10)  NOT NULL,
    policy_name             VARCHAR2(60)  NOT NULL,
    is_refundable           NUMBER(1)     NOT NULL,
    cancellation_window_hrs NUMBER(4)     NOT NULL,
    deposit_pct             NUMBER(4, 2)  NOT NULL,
    CONSTRAINT pk_dim_policy PRIMARY KEY (policy_id),
    CONSTRAINT uq_policy_name UNIQUE (policy_name),
    CONSTRAINT chk_policy_ref CHECK (is_refundable IN (0, 1)),
    CONSTRAINT chk_policy_win CHECK (cancellation_window_hrs >= 0),
    CONSTRAINT chk_policy_dep CHECK (deposit_pct BETWEEN 0 AND 1)
);

-- 5. DIM_GUEST (pseudonymized; zero PII)
CREATE TABLE DIM_GUEST (
    guest_id                  VARCHAR2(12)  NOT NULL,
    loyalty_tier              VARCHAR2(20)  NOT NULL,
    guest_segment             VARCHAR2(30)  NOT NULL,
    country                   VARCHAR2(50)  DEFAULT 'Unknown',
    city_tier                 VARCHAR2(20)  DEFAULT 'Unknown',
    is_repeat_guest           NUMBER(1)     NOT NULL,
    previous_cancellations    NUMBER(3)     NOT NULL,
    previous_completed_stays  NUMBER(3)     NOT NULL,
    account_created_date      DATE          NOT NULL,
    CONSTRAINT pk_dim_guest PRIMARY KEY (guest_id),
    CONSTRAINT chk_guest_loyalty CHECK (loyalty_tier IN ('None', 'Silver', 'Gold', 'Platinum')),
    CONSTRAINT chk_guest_segment CHECK (guest_segment IN ('Leisure', 'Business', 'Family', 'Corporate', 'Group')),
    CONSTRAINT chk_guest_repeat CHECK (is_repeat_guest IN (0, 1)),
    CONSTRAINT chk_guest_prev_c CHECK (previous_cancellations >= 0),
    CONSTRAINT chk_guest_prev_s CHECK (previous_completed_stays >= 0)
);

-- 6. DIM_DATE (role-playing date spine: YYYYMMDD surrogate key)
CREATE TABLE DIM_DATE (
    date_key      NUMBER(8)     NOT NULL,
    full_date     DATE          NOT NULL,
    year_num      NUMBER(4)     NOT NULL,
    quarter_num   NUMBER(1)     NOT NULL,
    month_num     NUMBER(2)     NOT NULL,
    month_name    VARCHAR2(15)  NOT NULL,
    year_month    VARCHAR2(7)   NOT NULL,
    season_name   VARCHAR2(20)  NOT NULL,
    day_name      VARCHAR2(12)  NOT NULL,
    is_weekend    NUMBER(1)     NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT uq_dim_date_full UNIQUE (full_date),
    CONSTRAINT chk_date_quarter CHECK (quarter_num BETWEEN 1 AND 4),
    CONSTRAINT chk_date_month CHECK (month_num BETWEEN 1 AND 12),
    CONSTRAINT chk_date_weekend CHECK (is_weekend IN (0, 1))
);

-- 7. FACT_BOOKING (main fact table: 1 row = 1 hotel reservation)
CREATE TABLE FACT_BOOKING (
    booking_id                VARCHAR2(12)   NOT NULL,
    hotel_id                  VARCHAR2(10)   NOT NULL,
    guest_id                  VARCHAR2(12)   NOT NULL,
    room_type_id              VARCHAR2(10)   NOT NULL,
    assigned_room_type_id     VARCHAR2(10)   NOT NULL,
    channel_id                VARCHAR2(10)   NOT NULL,
    policy_id                 VARCHAR2(10)   NOT NULL,
    booking_date_key          NUMBER(8)      NOT NULL,
    checkin_date_key          NUMBER(8)      NOT NULL,
    checkout_date_key         NUMBER(8)      NOT NULL,
    cancellation_date_key     NUMBER(8)      NULL,
    booking_date              DATE           NOT NULL,
    checkin_date              DATE           NOT NULL,
    checkout_date             DATE           NOT NULL,
    cancellation_date         DATE           NULL,
    lead_time_days            NUMBER(4)      NOT NULL,
    total_nights              NUMBER(3)      NOT NULL,
    weekend_nights            NUMBER(3)      NOT NULL,
    week_nights               NUMBER(3)      NOT NULL,
    adults                    NUMBER(2)      NOT NULL,
    children                  NUMBER(2)      NOT NULL,
    meal_plan                 VARCHAR2(20)   NOT NULL,
    special_requests          NUMBER(2)      NOT NULL,
    parking_spaces            NUMBER(1)      NOT NULL,
    adr_inr                   NUMBER(10, 2)  NOT NULL,
    total_booking_value_inr   NUMBER(12, 2)  NOT NULL,
    commission_inr            NUMBER(12, 2)  NOT NULL,
    retained_fee_inr          NUMBER(12, 2)  NOT NULL,
    realized_revenue_inr      NUMBER(12, 2)  NOT NULL,
    cancellation_loss_inr     NUMBER(12, 2)  NOT NULL,
    booking_status            VARCHAR2(20)   NOT NULL,
    is_cancelled              NUMBER(1)      NOT NULL,
    is_no_show                NUMBER(1)      NOT NULL,
    is_repeat_guest           NUMBER(1)      NOT NULL,
    room_mismatch_flag        NUMBER(1)      NOT NULL,
    guest_satisfaction_score  NUMBER(2, 1)   NULL,
    CONSTRAINT pk_fact_booking PRIMARY KEY (booking_id),
    CONSTRAINT fk_bk_hotel FOREIGN KEY (hotel_id) REFERENCES DIM_HOTEL (hotel_id),
    CONSTRAINT fk_bk_guest FOREIGN KEY (guest_id) REFERENCES DIM_GUEST (guest_id),
    CONSTRAINT fk_bk_room FOREIGN KEY (room_type_id) REFERENCES DIM_ROOM_TYPE (room_type_id),
    CONSTRAINT fk_bk_assigned_room FOREIGN KEY (assigned_room_type_id) REFERENCES DIM_ROOM_TYPE (room_type_id),
    CONSTRAINT fk_bk_channel FOREIGN KEY (channel_id) REFERENCES DIM_CHANNEL (channel_id),
    CONSTRAINT fk_bk_policy FOREIGN KEY (policy_id) REFERENCES DIM_POLICY (policy_id),
    CONSTRAINT fk_bk_dt_book FOREIGN KEY (booking_date_key) REFERENCES DIM_DATE (date_key),
    CONSTRAINT fk_bk_dt_ci FOREIGN KEY (checkin_date_key) REFERENCES DIM_DATE (date_key),
    CONSTRAINT fk_bk_dt_co FOREIGN KEY (checkout_date_key) REFERENCES DIM_DATE (date_key),
    CONSTRAINT fk_bk_dt_can FOREIGN KEY (cancellation_date_key) REFERENCES DIM_DATE (date_key),
    CONSTRAINT chk_bk_dates CHECK (booking_date <= checkin_date AND checkout_date > checkin_date),
    CONSTRAINT chk_bk_lead CHECK (lead_time_days >= 0),
    CONSTRAINT chk_bk_nights CHECK (total_nights >= 1 AND weekend_nights >= 0 AND week_nights >= 0),
    CONSTRAINT chk_bk_guests CHECK (adults >= 1 AND children >= 0),
    CONSTRAINT chk_bk_meal CHECK (meal_plan IN ('Room Only', 'BB', 'HB', 'FB')),
    CONSTRAINT chk_bk_adr CHECK (adr_inr > 0 AND adr_inr <= 100000),
    CONSTRAINT chk_bk_status CHECK (booking_status IN ('Completed', 'Cancelled', 'No-Show', 'Confirmed', 'Checked-In')),
    CONSTRAINT chk_bk_flags CHECK (
        is_cancelled IN (0, 1)
        AND is_no_show IN (0, 1)
        AND is_repeat_guest IN (0, 1)
        AND room_mismatch_flag IN (0, 1)
    ),
    CONSTRAINT chk_bk_sat CHECK (guest_satisfaction_score IS NULL OR guest_satisfaction_score BETWEEN 1.0 AND 5.0)
);

-- 8. FACT_BOOKING_EVENT (secondary fact table: 1 row = 1 lifecycle event)
CREATE TABLE FACT_BOOKING_EVENT (
    event_id         VARCHAR2(12)   NOT NULL,
    booking_id       VARCHAR2(12)   NOT NULL,
    event_type       VARCHAR2(30)   NOT NULL,
    event_timestamp  TIMESTAMP      NOT NULL,
    event_notes      VARCHAR2(255)  NULL,
    CONSTRAINT pk_fact_booking_event PRIMARY KEY (event_id),
    CONSTRAINT fk_ev_booking FOREIGN KEY (booking_id) REFERENCES FACT_BOOKING (booking_id),
    CONSTRAINT chk_ev_type CHECK (event_type IN (
        'Created', 'Modified', 'Room Upgraded', 'Check-In',
        'Check-Out', 'Cancelled', 'Refund Issued', 'No-Show'
    ))
);

-- Useful Indexes for Analytical Performance
CREATE INDEX idx_bk_checkin_dt   ON FACT_BOOKING (checkin_date_key);
CREATE INDEX idx_bk_hotel_status ON FACT_BOOKING (hotel_id, booking_status);
CREATE INDEX idx_bk_channel      ON FACT_BOOKING (channel_id);
CREATE INDEX idx_bk_policy       ON FACT_BOOKING (policy_id);
CREATE INDEX idx_bk_guest        ON FACT_BOOKING (guest_id);
CREATE INDEX idx_ev_booking      ON FACT_BOOKING_EVENT (booking_id);
