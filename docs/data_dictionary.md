# Data Dictionary — Hotel Booking and Cancellation Analysis

Complete column-level specification for all 7 tables (also available as machine-readable [data_dictionary.csv](data_dictionary.csv)). All keys use surrogate identifiers with **zero real PII**.

## Table Summary

| Table | Role | Primary Key | Foreign Keys |
| --- | --- | --- | --- |
| `hotels` | Dimension (`DIM_HOTEL`) | `hotel_id` | — |
| `room_types` | Dimension (`DIM_ROOM_TYPE`) | `room_type_id` | — |
| `booking_channels` | Dimension (`DIM_CHANNEL`) | `channel_id` | — |
| `deposit_policies` | Dimension (`DIM_POLICY`) | `policy_id` | — |
| `guests` | Dimension (`DIM_GUEST`) | `guest_id` | — |
| `bookings` | Main Fact (`FACT_BOOKING`) | `booking_id` | `hotel_id`, `guest_id`, `room_type_id`, `assigned_room_type_id`, `channel_id`, `policy_id` |
| `booking_events` | Secondary Fact (`FACT_BOOKING_EVENT`) | `event_id` | `booking_id` |

---

## Business Rules

1. **Cancellation Consistency:** `is_cancelled = 1` iff `booking_status = 'Cancelled'`.
2. **No-Show Consistency:** `is_no_show = 1` iff `booking_status = 'No-Show'`.
3. **Legitimately Null Fields:**
   - `cancellation_date` is `NULL` for all non-cancelled bookings.
   - `guest_satisfaction_score` is `NULL` for all non-completed bookings (`Cancelled`, `No-Show`, `Confirmed`, `Checked-In`).
4. **Revenue Identity:**
   - `total_booking_value_inr = ROUND(adr_inr * total_nights, 2)`
   - `cancellation_loss_inr = total_booking_value_inr - retained_fee_inr` when `booking_status = 'Cancelled'`, else `0`.
5. **Date Order:** `booking_date <= checkin_date < checkout_date`.
6. **Referential Integrity:** Every FK in `bookings` resolves to an existing PK in its parent dimension; every `booking_id` in `booking_events` resolves to a valid row in `bookings`.

---

## Column Definitions

### 1. `hotels`
| Column Name | Data Type | Description | Example Value | Validation Rule |
| --- | --- | --- | --- | --- |
| `hotel_id` | `VARCHAR2(10)` | Unique property identifier (PK) | `HTL001` | NOT NULL; PK; format `HTL###` |
| `hotel_name` | `VARCHAR2(100)` | Property display name | `Meridian Grand Marine Drive` | NOT NULL |
| `city` | `VARCHAR2(50)` | City | `Mumbai` | NOT NULL |
| `state` | `VARCHAR2(50)` | State | `Maharashtra` | NOT NULL |
| `region` | `VARCHAR2(20)` | Geographic region | `West` | IN (`North`,`South`,`West`,`East`) |
| `hotel_type` | `VARCHAR2(20)` | Property category | `City` | IN (`City`,`Resort`,`Business`,`Boutique`) |
| `star_rating` | `NUMBER(1)` | Star rating | `5` | BETWEEN 1 AND 5 |
| `total_rooms` | `NUMBER(4)` | Total sellable rooms | `210` | `> 0` |
| `opened_year` | `NUMBER(4)` | Opening year | `2014` | BETWEEN 1990 AND 2026 |

### 2. `room_types`
| Column Name | Data Type | Description | Example Value | Validation Rule |
| --- | --- | --- | --- | --- |
| `room_type_id` | `VARCHAR2(10)` | Room category ID (PK) | `RM01` | NOT NULL; PK |
| `room_type_name` | `VARCHAR2(50)` | Room category name | `Standard` | NOT NULL; UNIQUE |
| `room_tier` | `NUMBER(1)` | Tier ranking (1–6) | `1` | BETWEEN 1 AND 6 |
| `base_rate_inr` | `NUMBER(10,2)` | Baseline rack rate (INR) | `4200.00` | `> 0` |
| `max_occupancy` | `NUMBER(2)` | Maximum guests | `2` | BETWEEN 1 AND 8 |
| `room_size_sqm` | `NUMBER(4)` | Room floor area (m²) | `24` | `> 0` |

### 3. `booking_channels`
| Column Name | Data Type | Description | Example Value | Validation Rule |
| --- | --- | --- | --- | --- |
| `channel_id` | `VARCHAR2(10)` | Channel ID (PK) | `CH03` | NOT NULL; PK |
| `channel_name` | `VARCHAR2(60)` | Distribution channel | `OTA - Booking.com` | NOT NULL; UNIQUE |
| `channel_category` | `VARCHAR2(30)` | Channel group | `OTA` | IN (`Direct`,`OTA`,`Corporate`,`Partner`) |
| `commission_rate` | `NUMBER(5,4)` | Commission fraction | `0.1800` | BETWEEN 0 AND 0.50 |
| `booking_team` | `VARCHAR2(40)` | Owning internal team | `Distribution` | NOT NULL |

### 4. `deposit_policies`
| Column Name | Data Type | Description | Example Value | Validation Rule |
| --- | --- | --- | --- | --- |
| `policy_id` | `VARCHAR2(10)` | Policy ID (PK) | `POL02` | NOT NULL; PK |
| `policy_name` | `VARCHAR2(60)` | Policy label | `Refundable - Free Cancel 48h` | NOT NULL; UNIQUE |
| `is_refundable` | `NUMBER(1)` | Refundable flag | `1` | IN (`0`,`1`) |
| `cancellation_window_hrs` | `NUMBER(4)` | Free-cancel window (hrs) | `48` | `>= 0` |
| `deposit_pct` | `NUMBER(4,2)` | Upfront deposit fraction | `0.00` | BETWEEN 0 AND 1 |

### 5. `guests`
| Column Name | Data Type | Description | Example Value | Validation Rule |
| --- | --- | --- | --- | --- |
| `guest_id` | `VARCHAR2(12)` | Pseudonymized guest ID (PK) | `GST00001` | NOT NULL; PK |
| `loyalty_tier` | `VARCHAR2(20)` | Loyalty tier | `Gold` | IN (`None`,`Silver`,`Gold`,`Platinum`) |
| `guest_segment` | `VARCHAR2(30)` | Primary travel segment | `Leisure` | IN (`Leisure`,`Business`,`Family`,`Corporate`,`Group`) |
| `country` | `VARCHAR2(50)` | Country of origin | `India` | NULLABLE (imputed `'Unknown'`) |
| `city_tier` | `VARCHAR2(20)` | City tier | `Tier 1` | NULLABLE (imputed `'Unknown'`) |
| `is_repeat_guest` | `NUMBER(1)` | Repeat guest flag | `1` | IN (`0`,`1`) |
| `previous_cancellations` | `NUMBER(3)` | Prior cancellations | `0` | `>= 0` |
| `previous_completed_stays` | `NUMBER(3)` | Prior completed stays | `4` | `>= 0` |
| `account_created_date` | `DATE` | Profile creation date | `2022-05-14` | Valid ISO date |

### 6. `bookings`
| Column Name | Data Type | Description | Example Value | Validation Rule |
| --- | --- | --- | --- | --- |
| `booking_id` | `VARCHAR2(12)` | Unique booking ID (PK) | `BK000001` | NOT NULL; PK |
| `hotel_id` | `VARCHAR2(10)` | Hotel FK | `HTL001` | FK -> `hotels.hotel_id` |
| `guest_id` | `VARCHAR2(12)` | Guest FK | `GST00001` | FK -> `guests.guest_id` |
| `room_type_id` | `VARCHAR2(10)` | Reserved room FK | `RM03` | FK -> `room_types.room_type_id` |
| `assigned_room_type_id` | `VARCHAR2(10)` | Assigned room FK | `RM04` | FK -> `room_types.room_type_id` |
| `channel_id` | `VARCHAR2(10)` | Channel FK | `CH03` | FK -> `booking_channels.channel_id` |
| `policy_id` | `VARCHAR2(10)` | Policy FK | `POL02` | FK -> `deposit_policies.policy_id` |
| `booking_date` | `DATE` | Booking creation date | `2024-03-10` | `<= checkin_date` |
| `checkin_date` | `DATE` | Arrival date | `2024-05-18` | Valid ISO date |
| `checkout_date` | `DATE` | Departure date | `2024-05-21` | `> checkin_date` |
| `cancellation_date` | `DATE` | Cancellation date | `2024-04-20` | NULLABLE (non-error if not Cancelled) |
| `lead_time_days` | `NUMBER(4)` | Booking-to-arrival days | `69` | `>= 0` |
| `total_nights` | `NUMBER(3)` | Total nights stayed/booked | `3` | `>= 1` |
| `weekend_nights` | `NUMBER(3)` | Fri/Sat nights | `2` | `>= 0` |
| `week_nights` | `NUMBER(3)` | Sun–Thu nights | `1` | `>= 0` |
| `adults` | `NUMBER(2)` | Adult guests | `2` | `>= 1` |
| `children` | `NUMBER(2)` | Child guests | `0` | `>= 0` |
| `meal_plan` | `VARCHAR2(20)` | Meal plan code | `BB` | IN (`Room Only`,`BB`,`HB`,`FB`) |
| `special_requests` | `NUMBER(2)` | Special requests count | `1` | `>= 0` |
| `parking_spaces` | `NUMBER(1)` | Parking spaces | `0` | IN (`0`,`1`,`2`) |
| `adr_inr` | `NUMBER(10,2)` | Average Daily Rate (INR) | `8450.50` | `> 0` and `<= 100000` |
| `total_booking_value_inr` | `NUMBER(12,2)` | Gross value (ADR × nights) | `25351.50` | `>= 0` |
| `commission_inr` | `NUMBER(12,2)` | Channel commission (INR) | `4563.27` | `>= 0` |
| `retained_fee_inr` | `NUMBER(12,2)` | Retained fee (INR) | `0.00` | `>= 0` |
| `realized_revenue_inr` | `NUMBER(12,2)` | Realized revenue (INR) | `25351.50` | `>= 0` |
| `cancellation_loss_inr` | `NUMBER(12,2)` | Revenue lost on cancel | `0.00` | `>= 0` |
| `booking_status` | `VARCHAR2(20)` | Reservation status | `Completed` | IN (`Completed`,`Cancelled`,`No-Show`,`Confirmed`,`Checked-In`) |
| `is_cancelled` | `NUMBER(1)` | Cancellation flag | `0` | IN (`0`,`1`) |
| `is_no_show` | `NUMBER(1)` | No-show flag | `0` | IN (`0`,`1`) |
| `is_repeat_guest` | `NUMBER(1)` | Repeat guest flag | `1` | IN (`0`,`1`) |
| `room_mismatch_flag` | `NUMBER(1)` | Room mismatch flag | `0` | IN (`0`,`1`) |
| `guest_satisfaction_score` | `NUMBER(2,1)` | Post-stay score (1–5) | `4.4` | NULLABLE (non-error unless Completed) |

### 7. `booking_events`
| Column Name | Data Type | Description | Example Value | Validation Rule |
| --- | --- | --- | --- | --- |
| `event_id` | `VARCHAR2(12)` | Event ID (PK) | `EVT000001` | NOT NULL; PK |
| `booking_id` | `VARCHAR2(12)` | Booking FK | `BK000001` | FK -> `bookings.booking_id` |
| `event_type` | `VARCHAR2(30)` | Event action | `Check-In` | Controlled vocabulary |
| `event_timestamp` | `TIMESTAMP` | Event date/time | `2024-05-18 14:22:00` | Valid timestamp |
| `event_notes` | `VARCHAR2(255)` | Free-text note | `Guest checked in` | NULLABLE |
