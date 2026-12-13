# Star Schema & Data Warehouse Design

See the Mermaid ER diagram in [er_diagram.mmd](er_diagram.mmd) and the Oracle DDL in [../sql/oracle_schema.sql](../sql/oracle_schema.sql).

## 1. Architecture Overview

The analytical warehouse uses a **constellation (multi-fact star) schema** centered on hotel reservations:

- **Primary Fact Table (`FACT_BOOKING`):**
  - **Grain:** One row per unique hotel reservation (`booking_id`).
  - **Measures:** `lead_time_days`, `total_nights`, `weekend_nights`, `week_nights`, `adults`, `children`, `special_requests`, `parking_spaces`, `adr_inr`, `total_booking_value_inr`, `commission_inr`, `retained_fee_inr`, `realized_revenue_inr`, `cancellation_loss_inr`, `guest_satisfaction_score`.
  - **Degenerate / Flag Attributes:** `meal_plan`, `booking_status`, `is_cancelled`, `is_no_show`, `is_repeat_guest`, `room_mismatch_flag`.

- **Secondary Event Fact Table (`FACT_BOOKING_EVENT`):**
  - **Grain:** One row per reservation lifecycle event (`event_id`).
  - Tracks `Created`, `Modified`, `Room Upgraded`, `Check-In`, `Check-Out`, `Cancelled`, `Refund Issued`, and `No-Show` timestamps.

- **Six Conformed Dimension Tables:**
  1. `DIM_HOTEL` (12 properties — geography, type, star rating, room capacity)
  2. `DIM_GUEST` (~8,500 pseudonymized guests — loyalty, segment, origin, prior history)
  3. `DIM_ROOM_TYPE` (6 room categories — **role-playing** for both `room_type_id` reserved and `assigned_room_type_id` assigned)
  4. `DIM_CHANNEL` (6 booking channels — category, commission rate, owning team)
  5. `DIM_POLICY` (4 deposit/cancellation policies — refundable flag, window hours, deposit %)
  6. `DIM_DATE` (calendar spine — **role-playing** for `booking_date_key`, `checkin_date_key`, `checkout_date_key`, and nullable `cancellation_date_key`)

## 2. Fact-to-Dimension Relationships

| Relationship | Cardinality | Join Key | Notes |
| --- | --- | --- | --- |
| `DIM_HOTEL` → `FACT_BOOKING` | 1 : N | `hotel_id` | Mandatory |
| `DIM_GUEST` → `FACT_BOOKING` | 1 : N | `guest_id` | Mandatory |
| `DIM_ROOM_TYPE` → `FACT_BOOKING` (Reserved) | 1 : N | `room_type_id` | Mandatory |
| `DIM_ROOM_TYPE` → `FACT_BOOKING` (Assigned) | 1 : N | `assigned_room_type_id` | Role-playing |
| `DIM_CHANNEL` → `FACT_BOOKING` | 1 : N | `channel_id` | Mandatory |
| `DIM_POLICY` → `FACT_BOOKING` | 1 : N | `policy_id` | Mandatory |
| `DIM_DATE` → `FACT_BOOKING` (Booking) | 1 : N | `booking_date_key` | Role-playing (`YYYYMMDD`) |
| `DIM_DATE` → `FACT_BOOKING` (Check-in) | 1 : N | `checkin_date_key` | Role-playing (primary analysis axis) |
| `DIM_DATE` → `FACT_BOOKING` (Check-out) | 1 : N | `checkout_date_key` | Role-playing |
| `DIM_DATE` → `FACT_BOOKING` (Cancellation) | 1 : N | `cancellation_date_key` | Role-playing, **nullable** |
| `FACT_BOOKING` → `FACT_BOOKING_EVENT` | 1 : N | `booking_id` | Event history drill-down |

## 3. Recreating the Diagram in draw.io (Optional)

1. Open [https://app.diagrams.net/](https://app.diagrams.net/) and create a blank diagram.
2. Select **Arrange → Insert → Advanced → Mermaid...**.
3. Paste the contents of `docs/er_diagram.mmd` and click **Insert**.
4. Apply a clean color palette: light blue headers for `FACT_*` tables, soft teal/slate headers for `DIM_*` tables.
5. Label the three role-playing `DIM_DATE` relationships (`Booking`, `Check-In`, `Check-Out`, `Cancellation`) and both `DIM_ROOM_TYPE` relationships (`Reserved`, `Assigned`).
6. Export as PNG/SVG into `reports/charts/` for your final presentation slides.
