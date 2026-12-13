# Software Requirements Specification (SRS)
## Hotel Booking and Cancellation Analysis Platform

---

## 1. Introduction

- **Purpose:** Specify the functional, non-functional, data, and acceptance requirements for the end-to-end **Hotel Booking and Cancellation Analysis** academic project built for Meridian Grand Hospitality Group (MGH).
- **Scope:** Covers synthetic relational data generation, controlled quality-issue injection, automated Python cleaning, Oracle SQL star-schema design and analytical querying, KPI & visualization generation, Jupyter Notebook storytelling, Power BI dashboard specifications, and an interactive Streamlit web dashboard.
- **Objectives:** Deliver a reproducible, industry-oriented analytics artifact demonstrating practical data engineering, SQL, BI, Python, and visualization skills suitable for a B.Tech 2nd-year Data Analytics portfolio.
- **Intended Audience:** Academic evaluators, hospitality revenue-management stakeholders (decision-makers), and data analysts extending or reviewing the repository.

---

## 2. Overall Description

### User Roles
| Role | Primary Responsibilities |
| --- | --- |
| **Data Analyst** | Runs Python generation, cleaning, and analysis scripts; executes Oracle SQL scripts; maintains documentation and Jupyter Notebook. |
| **Hospitality Decision-Maker (Revenue Manager)** | Explores interactive Streamlit/Power BI dashboards, filters by city/hotel/channel/policy/date, reviews cancellation drivers and KPI trends. |
| **Academic Evaluator** | Verifies reproducibility, code modularity, SQL correctness, data-quality manifest alignment, documentation completeness, and ethical compliance. |

### System Environment
- **OS:** macOS (compatible with Linux/Windows using relative paths).
- **Language:** Python 3.10+ (tested on Python 3.13.5).
- **Libraries:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `streamlit`, `scikit-learn`, `jupyter`, `nbformat`, `nbconvert`, `ipykernel`.
- **Database Target:** Oracle Database 19c / 21c / 23c (standard Oracle SQL syntax; optional SQLite validation script clearly separated if used).
- **BI Tool:** Power BI Desktop (manual build package + DAX + CSV exports provided when Power BI Desktop is unavailable).

### Assumptions, Dependencies, and Constraints
- Fixed random seed (`42`) guarantees identical synthetic datasets across machines.
- All file references inside scripts, notebooks, and Streamlit use relative paths from the project root.
- No live hotel PMS API or real guest PII is accessed.
- All financial values are expressed in Indian Rupees (INR).

---

## 3. Functional Requirements

| ID | Description | Priority |
| --- | --- | --- |
| FR1 | Generate 7 interconnected synthetic CSV tables in `data/raw/` with configurable seed, row count, and 24-month date range. | High |
| FR2 | Inject at least 8 controlled data-quality issue types (duplicates, missing values, casing/label inconsistencies, invalid categories, bad date formats, negative durations, impossible numerics, orphan FKs, mixed flag encodings) while preserving legitimately null post-stay values. | High |
| FR3 | Export `reports/injected_issues_manifest.csv` recording every injected issue type and exact count. | High |
| FR4 | Read all raw CSVs in `scripts/clean_data.py`, apply documented cleaning/standardization/deduplication rules, and write cleaned CSVs to `data/clean/`. | High |
| FR5 | Generate `reports/data_quality_log.csv` and print a cleaning summary (original, cleaned, duplicates, missing, invalid, corrected, retained, excluded). | High |
| FR6 | Provide Oracle SQL DDL (`sql/oracle_schema.sql`) implementing a star schema with PKs, FKs, CHECK constraints, indexes, and role-playing `DIM_DATE`. | High |
| FR7 | Provide Oracle SQL load (`sql/oracle_load.sql`), views (`sql/oracle_views.sql`), and >=10 analytical queries (`sql/oracle_queries.sql`) demonstrating `JOIN`, `LEFT JOIN`, `GROUP BY`, `HAVING`, `CASE WHEN`, subqueries, CTEs, `RANK()`, `ROW_NUMBER()`, and `LAG()`. | High |
| FR8 | Compute 12 documented KPIs in `scripts/analyze_data.py` with zero-division guards and export `reports/kpis.json`. | High |
| FR9 | Generate at least 6 publication-ready charts in `reports/charts/` from cleaned data only. | High |
| FR10 | Implement a baseline scikit-learn cancellation classifier (optional stretch) evaluating precision, recall, F1, and feature importance with class-imbalance handling. | Low |
| FR11 | Deliver an end-to-end executable Jupyter Notebook (`notebooks/Hotel_Booking_and_Cancellation_Analysis_Analysis.ipynb`) with Markdown narrative before every code cell. | High |
| FR12 | Deliver Power BI-ready exports, `.dax` measure file, model instructions, and 3-page layout specification. | Medium |
| FR13 | Deliver a multi-section Streamlit web dashboard (`app/streamlit_app.py`) with sidebar filters (date + 5 dimensions), 4+ KPI cards, 4+ Plotly charts, dynamic insights, filtered CSV download, and graceful empty-filter handling. | High |
| FR14 | Document business insights, recommendations, operational improvements, and limitations in `docs/insights.md` backed by computed values. | High |

---

## 4. Non-Functional Requirements

| ID | Requirement | Measurement Method | Expected Standard |
| --- | --- | --- | --- |
| NFR1 | **Performance** | Wall-clock timing of `generate_data.py`, `clean_data.py`, `analyze_data.py` | Each script completes in under 30 seconds |
| NFR2 | **Reliability** | Empty-filter test in Streamlit; zero-division checks in SQL/Python | Zero unhandled exceptions; graceful empty states |
| NFR3 | **Data Accuracy** | Compare `injected_issues_manifest.csv` vs. `data_quality_log.csv` | 100% of injected rule violations logged & handled |
| NFR4 | **Maintainability** | Code review of folder structure, comments, constants, relative paths | Modular, PEP 8 readable, beginner-friendly scripts |
| NFR5 | **Usability** | Inspect Streamlit theme, layout, axis labels, chart titles, legends | Responsive layout, clear units (INR, %), readable labels |
| NFR6 | **Reproducibility** | Re-run generation twice with same seed and compare row counts/hashes | Identical outputs across runs |
| NFR7 | **Data Privacy & Ethics** | Inspect schemas for PII; check synthetic disclosure statements | Zero real PII; explicit synthetic disclaimer everywhere |

---

## 5. Data Requirements

All 7 CSV tables use `UTF-8` encoding with header rows:
1. `hotels.csv` — `hotel_id`, `hotel_name`, `city`, `state`, `region`, `hotel_type`, `star_rating`, `total_rooms`, `opened_year`
2. `room_types.csv` — `room_type_id`, `room_type_name`, `room_tier`, `base_rate_inr`, `max_occupancy`, `room_size_sqm`
3. `booking_channels.csv` — `channel_id`, `channel_name`, `channel_category`, `commission_rate`, `booking_team`
4. `deposit_policies.csv` — `policy_id`, `policy_name`, `is_refundable`, `cancellation_window_hrs`, `deposit_pct`
5. `guests.csv` — `guest_id`, `loyalty_tier`, `guest_segment`, `country`, `city_tier`, `is_repeat_guest`, `previous_cancellations`, `previous_completed_stays`, `account_created_date`
6. `bookings.csv` — `booking_id`, `hotel_id`, `guest_id`, `room_type_id`, `assigned_room_type_id`, `channel_id`, `policy_id`, `booking_date`, `checkin_date`, `checkout_date`, `cancellation_date`, `lead_time_days`, `total_nights`, `weekend_nights`, `week_nights`, `adults`, `children`, `meal_plan`, `special_requests`, `parking_spaces`, `adr_inr`, `total_booking_value_inr`, `commission_inr`, `retained_fee_inr`, `realized_revenue_inr`, `cancellation_loss_inr`, `booking_status`, `is_cancelled`, `is_no_show`, `is_repeat_guest`, `room_mismatch_flag`, `guest_satisfaction_score`
7. `booking_events.csv` — `event_id`, `booking_id`, `event_type`, `event_timestamp`, `event_notes`

Full column-level metadata, types, examples, and validation rules are maintained in `docs/data_dictionary.md` and `docs/data_dictionary.csv`.

---

## 6. Acceptance Criteria

- All 7 raw CSVs and 7 cleaned CSVs exist and pass schema validation.
- `reports/data_quality_log.csv` reconciles against `reports/injected_issues_manifest.csv`.
- `sql/oracle_schema.sql`, `sql/oracle_load.sql`, `sql/oracle_views.sql`, and `sql/oracle_queries.sql` contain valid Oracle SQL with >=10 documented queries.
- `reports/kpis.json` contains all 12 KPIs and `reports/charts/` contains >=6 PNG charts.
- `notebooks/Hotel_Booking_and_Cancellation_Analysis_Analysis.ipynb` executes cleanly top-to-bottom with outputs embedded.
- `powerbi/` contains Power BI-ready CSVs, `dax_measures.dax`, and `POWERBI_SETUP.md`.
- `app/streamlit_app.py` compiles cleanly, loads relative paths, and updates KPIs/charts/insights across all filters.
- `README.md`, `requirements.txt`, `.gitignore`, and `docs/insights.md` are complete and internally consistent.
