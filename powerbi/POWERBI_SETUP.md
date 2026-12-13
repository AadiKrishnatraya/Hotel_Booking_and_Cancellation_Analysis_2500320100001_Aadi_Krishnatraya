# Power BI Dashboard Build Package

> **Environment Note:** Power BI Desktop is a Windows-only application and is **not available on macOS**. No `.pbix` binary is claimed to exist in this repository. Instead, all Power BI-ready cleaned CSV exports (`data/clean/*.csv`), verified DAX measures (`powerbi/dax_measures.dax`), star-schema relationships, and step-by-step layout instructions are provided below.

---

## 1. Data Model Setup

1. Open **Power BI Desktop → Home → Get Data → Text/CSV**.
2. Import all 7 cleaned CSVs from `data/clean/`:
   - `bookings.csv` (Fact)
   - `hotels.csv`, `guests.csv`, `room_types.csv`, `booking_channels.csv`, `deposit_policies.csv` (Dimensions)
   - `booking_events.csv` (Secondary Event Fact)
3. Create a calculated calendar table **`DIM_DATE`** in **Modeling → New Table**:
   ```dax
   DIM_DATE =
   ADDCOLUMNS (
       CALENDAR ( DATE ( 2023, 7, 1 ), DATE ( 2026, 1, 31 ) ),
       "Year", YEAR ( [Date] ),
       "Quarter", "Q" & QUARTER ( [Date] ),
       "Month Num", MONTH ( [Date] ),
       "Month Name", FORMAT ( [Date], "MMM" ),
       "Year-Month", FORMAT ( [Date], "YYYY-MM" ),
       "Season",
           SWITCH (
               MONTH ( [Date] ),
               1, "Peak", 5, "Peak", 6, "Peak", 11, "Peak", 12, "Peak",
               7, "Monsoon/Off-Peak", 8, "Monsoon/Off-Peak", 9, "Monsoon/Off-Peak",
               "Shoulder"
           )
   )
   ```
4. Mark `DIM_DATE` as a **Date Table** on `[Date]`.
5. Configure **Model View** relationships (all `1 : *`, Single direction):
   - `hotels[hotel_id]` → `bookings[hotel_id]`
   - `guests[guest_id]` → `bookings[guest_id]`
   - `room_types[room_type_id]` → `bookings[room_type_id]` (Active)
   - `room_types[room_type_id]` → `bookings[assigned_room_type_id]` (Inactive)
   - `booking_channels[channel_id]` → `bookings[channel_id]`
   - `deposit_policies[policy_id]` → `bookings[policy_id]`
   - `DIM_DATE[Date]` → `bookings[checkin_date]` (Active)
   - `DIM_DATE[Date]` → `bookings[booking_date]` (Inactive)
   - `DIM_DATE[Date]` → `bookings[cancellation_date]` (Inactive)
   - `bookings[booking_id]` → `booking_events[booking_id]`
6. Create a blank measure table (`_Measures`) and paste every measure from [dax_measures.dax](dax_measures.dax).

---

## 2. Three-Page Dashboard Layout

**Theme:** Clean corporate navy (`#1E3A5F`), teal (`#2A9D8F`), amber (`#E9C46A`), and coral alert (`#E45756`) on a soft `#F8FAFC` canvas.

**Global Slicers (top/left pane synced across pages):**
- `DIM_DATE[Date]` (Between slider)
- `hotels[city]` / `hotels[hotel_type]`
- `booking_channels[channel_name]`
- `deposit_policies[policy_name]`
- `guests[loyalty_tier]`
- `bookings[booking_status]`

### Page 1 — Executive Overview
- **Top Row (4 KPI Cards):** `Total Bookings`, `Cancellation Rate %`, `Realized Revenue INR`, `Cancellation Revenue Loss INR`.
- **Middle Left (Line & Clustered Column):** Monthly `Total Bookings` (bars) & `Cancellation Rate %` (line) by `Year-Month` with drill-down `Year → Quarter → Month`.
- **Middle Right (Stacked Bar):** Bookings by `hotel_type` split by `booking_status`.
- **Bottom Left (Donut):** Booking share by `channel_category`.
- **Bottom Right (Horizontal Bar):** `Cancellation Revenue Loss INR` by `policy_name`.

### Page 2 — Performance and Drivers
- **KPI Strip:** `ADR INR`, `Net ADR INR`, `Revenue Loss Rate %`, `Avg Lead Time Days`.
- **Visual 1:** `Cancellation Rate %` by `lead_time_bucket` (calculated column matching Python/SQL buckets).
- **Visual 2:** Matrix Heatmap (`policy_name` × `lead_time_bucket`) conditionally formatted by `Cancellation Rate %`.
- **Visual 3:** Top & Bottom Hotel Ranking bar chart (`hotel_name` vs `Cancellation Rate %`).
- **Visual 4:** Gross `ADR INR` vs `Net ADR INR` clustered bar by `channel_name`.

### Page 3 — Segments and Details
- **Visual 1:** `Cancellation Rate %` & `Avg Guest Satisfaction` by `loyalty_tier` and `guest_segment`.
- **Visual 2:** Map or Clustered Bar of `Realized Revenue INR` & `Cancellation Loss INR` by `city` / `region`.
- **Visual 3:** Histogram / Column distribution of `total_nights` and `adr_inr` across `room_type_name`.
- **Visual 4 (Detail Table):** Searchable reservation table (`booking_id`, `checkin_date`, `hotel_name`, `channel_name`, `policy_name`, `lead_time_days`, `adr_inr`, `booking_status`, `guest_satisfaction_score`) with conditional status badges.

---

## 3. Save & Validate

1. Verify `Total Bookings` matches `14,945` (or exact row count in `data/clean/bookings.csv`).
2. Cross-check `Cancellation Rate %`, `ADR INR`, and `Realized Revenue INR` against `reports/kpis.json`.
3. Save as `powerbi/Hotel_Booking_Cancellation_Dashboard.pbix`.
