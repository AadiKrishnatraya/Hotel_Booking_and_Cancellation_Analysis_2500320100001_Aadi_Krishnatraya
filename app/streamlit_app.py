"""Interactive Streamlit Web Dashboard — Hotel Booking and Cancellation Analysis.

Reads cleaned CSVs from data/clean/ using relative paths.
Every KPI, Plotly chart, insight statement, and downloadable table updates
dynamically when sidebar filters change, and handles empty results safely.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Hotel Booking & Cancellation Analysis",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"

SEASON_MAP = {
    1: "Peak", 2: "Shoulder", 3: "Shoulder", 4: "Shoulder",
    5: "Peak", 6: "Peak", 7: "Monsoon/Off-Peak", 8: "Monsoon/Off-Peak",
    9: "Monsoon/Off-Peak", 10: "Shoulder", 11: "Peak", 12: "Peak",
}


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load and merge cleaned relational CSV tables from data/clean/."""
    bookings = pd.read_csv(CLEAN_DIR / "bookings.csv")
    hotels = pd.read_csv(CLEAN_DIR / "hotels.csv")
    guests = pd.read_csv(CLEAN_DIR / "guests.csv", keep_default_na=False)
    rooms = pd.read_csv(CLEAN_DIR / "room_types.csv")
    channels = pd.read_csv(CLEAN_DIR / "booking_channels.csv")
    policies = pd.read_csv(CLEAN_DIR / "deposit_policies.csv")

    df = (
        bookings
        .merge(hotels, on="hotel_id", how="left")
        .merge(guests[["guest_id", "loyalty_tier", "guest_segment", "country", "city_tier", "previous_cancellations"]], on="guest_id", how="left")
        .merge(rooms[["room_type_id", "room_type_name", "base_rate_inr"]], on="room_type_id", how="left")
        .merge(channels[["channel_id", "channel_name", "channel_category", "commission_rate"]], on="channel_id", how="left")
        .merge(policies[["policy_id", "policy_name", "is_refundable", "deposit_pct"]], on="policy_id", how="left")
    )
    df["checkin_dt"] = pd.to_datetime(df["checkin_date"])
    df["year_month"] = df["checkin_dt"].dt.to_period("M").astype(str)
    df["season"] = df["checkin_dt"].dt.month.map(SEASON_MAP)
    df["lead_time_bucket"] = pd.cut(
        df["lead_time_days"],
        bins=[-1, 7, 30, 60, 120, 9999],
        labels=["0-7 Days", "8-30 Days", "31-60 Days", "61-120 Days", "121+ Days"],
    ).astype(str)
    return df


def format_inr(value: float) -> str:
    """Format INR values compactly in Cr / L for KPI cards."""
    if value >= 1e7:
        return f"₹{value / 1e7:,.2f} Cr"
    if value >= 1e5:
        return f"₹{value / 1e5:,.2f} L"
    return f"₹{value:,.0f}"


def main() -> None:
    df = load_data()

    st.title("🏨 Hotel Booking & Cancellation Analysis")
    st.caption(
        "Data Source: Cleaned relational CSVs (`data/clean/`) — **Synthetic Dataset** "
        "(Meridian Grand Hospitality Group, `SEED = 42`). Findings represent modeled relationships, not real-world facts."
    )

    # Sidebar Navigation & Filters
    st.sidebar.header("Navigation")
    page = st.sidebar.radio("Go to section", ["Overview", "Drivers & Analysis", "Insights", "Data Explorer"])

    st.sidebar.divider()
    st.sidebar.header("Filters")

    min_date = df["checkin_dt"].min().date()
    max_date = df["checkin_dt"].max().date()
    date_range = st.sidebar.date_input("Check-In Date Range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

    cities = sorted(df["city"].dropna().unique())
    sel_cities = st.sidebar.multiselect("City", cities, default=cities)

    hotel_types = sorted(df["hotel_type"].dropna().unique())
    sel_hotel_types = st.sidebar.multiselect("Hotel Type", hotel_types, default=hotel_types)

    channels = sorted(df["channel_name"].dropna().unique())
    sel_channels = st.sidebar.multiselect("Booking Channel", channels, default=channels)

    policies = sorted(df["policy_name"].dropna().unique())
    sel_policies = st.sidebar.multiselect("Deposit Policy", policies, default=policies)

    loyalty_tiers = sorted(df["loyalty_tier"].dropna().unique())
    sel_loyalty = st.sidebar.multiselect("Loyalty Tier", loyalty_tiers, default=loyalty_tiers)

    # Apply filters safely
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_d, end_d = date_range
    else:
        start_d, end_d = min_date, max_date

    filtered = df[
        (df["checkin_dt"].dt.date >= start_d)
        & (df["checkin_dt"].dt.date <= end_d)
        & (df["city"].isin(sel_cities))
        & (df["hotel_type"].isin(sel_hotel_types))
        & (df["channel_name"].isin(sel_channels))
        & (df["policy_name"].isin(sel_policies))
        & (df["loyalty_tier"].isin(sel_loyalty))
    ].copy()

    if filtered.empty:
        st.warning("No bookings match the selected filters. Please widen your filter criteria in the sidebar.")
        return

    # KPI Calculations (zero-division safe)
    total_bookings = len(filtered)
    cancelled_count = int((filtered["booking_status"] == "Cancelled").sum())
    cancel_rate = (cancelled_count / total_bookings * 100) if total_bookings else 0.0
    total_nights = filtered["total_nights"].sum()
    adr = (filtered["total_booking_value_inr"].sum() / total_nights) if total_nights else 0.0
    realized_rev = filtered["realized_revenue_inr"].sum()
    cancel_loss = filtered["cancellation_loss_inr"].sum()
    gross_val = filtered["total_booking_value_inr"].sum()
    loss_rate = (cancel_loss / gross_val * 100) if gross_val else 0.0
    sat_vals = filtered.loc[filtered["booking_status"] == "Completed", "guest_satisfaction_score"].dropna()
    avg_sat = sat_vals.mean() if not sat_vals.empty else None

    if page == "Overview":
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Bookings", f"{total_bookings:,}")
        c2.metric("Cancellation Rate", f"{cancel_rate:.1f}%", f"{cancelled_count:,} cancelled", delta_color="inverse")
        c3.metric("Realized Revenue", format_inr(realized_rev), f"ADR: ₹{adr:,.0f}")
        c4.metric("Cancellation Loss", format_inr(cancel_loss), f"{loss_rate:.1f}% of gross value", delta_color="inverse")

        st.divider()
        col_left, col_right = st.columns((1.4, 1))

        with col_left:
            monthly = (
                filtered.groupby("year_month", as_index=False)
                .agg(bookings=("booking_id", "count"), cancel_rate=("is_cancelled", lambda s: s.mean() * 100))
                .sort_values("year_month")
            )
            fig_trend = go.Figure()
            fig_trend.add_bar(x=monthly["year_month"], y=monthly["bookings"], name="Bookings", marker_color="#1E3A5F")
            fig_trend.add_scatter(x=monthly["year_month"], y=monthly["cancel_rate"], name="Cancel Rate (%)", yaxis="y2", mode="lines+markers", line=dict(color="#E45756", width=2.5))
            fig_trend.update_layout(
                title="Monthly Booking Volume & Cancellation Rate",
                xaxis_title="Check-In Month",
                yaxis_title="Bookings",
                yaxis2=dict(title="Cancel Rate (%)", overlaying="y", side="right", rangemode="tozero"),
                legend=dict(orientation="h", y=1.12),
                height=380,
                margin=dict(l=20, r=20, t=50, b=20),
            )
            st.plotly_chart(fig_trend, width="stretch")

        with col_right:
            status_df = filtered["booking_status"].value_counts().reset_index()
            status_df.columns = ["booking_status", "count"]
            fig_status = px.pie(
                status_df, names="booking_status", values="count", hole=0.45,
                title="Reservation Status Mix",
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            fig_status.update_layout(height=380, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_status, width="stretch")

        col_b1, col_b2 = st.columns(2)
        with col_b1:
            ch_df = filtered.groupby("channel_name", as_index=False).agg(bookings=("booking_id", "count"), cancel_rate=("is_cancelled", lambda s: s.mean() * 100)).sort_values("cancel_rate", ascending=True)
            fig_ch = px.bar(
                ch_df, x="cancel_rate", y="channel_name", orientation="h", text_auto=".1f",
                title="Cancellation Rate (%) by Booking Channel",
                labels={"cancel_rate": "Cancellation Rate (%)", "channel_name": ""},
                color="cancel_rate", color_continuous_scale="YlOrRd",
            )
            fig_ch.update_layout(height=340, coloraxis_showscale=False)
            st.plotly_chart(fig_ch, width="stretch")

        with col_b2:
            pol_df = filtered.groupby("policy_name", as_index=False).agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100), cancel_loss=("cancellation_loss_inr", "sum")).sort_values("cancel_rate", ascending=True)
            fig_pol = px.bar(
                pol_df, x="cancel_rate", y="policy_name", orientation="h", text_auto=".1f",
                title="Cancellation Rate (%) by Deposit Policy",
                labels={"cancel_rate": "Cancellation Rate (%)", "policy_name": ""},
                color="cancel_rate", color_continuous_scale="Blues",
            )
            fig_pol.update_layout(height=340, coloraxis_showscale=False)
            st.plotly_chart(fig_pol, width="stretch")

    elif page == "Drivers & Analysis":
        st.subheader("Cancellation Drivers & Revenue Economics")
        c1, c2 = st.columns(2)

        with c1:
            bucket_order = ["0-7 Days", "8-30 Days", "31-60 Days", "61-120 Days", "121+ Days"]
            lt_df = filtered.groupby("lead_time_bucket", as_index=False).agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100), bookings=("booking_id", "count"))
            lt_df["order"] = lt_df["lead_time_bucket"].map({b: i for i, b in enumerate(bucket_order)})
            lt_df = lt_df.sort_values("order")
            fig_lt = px.bar(
                lt_df, x="lead_time_bucket", y="cancel_rate", text_auto=".1f",
                title="Cancellation Rate (%) by Lead-Time Bucket",
                labels={"lead_time_bucket": "Lead Time Bucket", "cancel_rate": "Cancellation Rate (%)"},
                color="cancel_rate", color_continuous_scale="OrRd",
            )
            fig_lt.update_layout(height=360, coloraxis_showscale=False)
            st.plotly_chart(fig_lt, width="stretch")

        with c2:
            heat = filtered.pivot_table(index="policy_name", columns="lead_time_bucket", values="is_cancelled", aggfunc="mean") * 100
            cols = [b for b in bucket_order if b in heat.columns]
            heat = heat[cols]
            fig_heat = px.imshow(
                heat, text_auto=".1f", aspect="auto", color_continuous_scale="YlOrRd",
                title="Heatmap: Cancellation Rate (%) — Policy × Lead Time",
                labels={"color": "Cancel %"},
            )
            fig_heat.update_layout(height=360)
            st.plotly_chart(fig_heat, width="stretch")

        hotel_df = (
            filtered.groupby("hotel_name", as_index=False)
            .agg(
                bookings=("booking_id", "count"),
                cancel_rate=("is_cancelled", lambda s: s.mean() * 100),
                realized_rev=("realized_revenue_inr", "sum"),
                cancel_loss=("cancellation_loss_inr", "sum"),
            )
            .sort_values("cancel_rate", ascending=True)
        )
        fig_htl = px.bar(
            hotel_df, x="cancel_rate", y="hotel_name", orientation="h", text_auto=".1f",
            title="Property Ranking by Cancellation Rate (%)",
            labels={"cancel_rate": "Cancellation Rate (%)", "hotel_name": ""},
            color="cancel_rate", color_continuous_scale="RdYlBu_r",
        )
        fig_htl.update_layout(height=420, coloraxis_showscale=False)
        st.plotly_chart(fig_htl, width="stretch")

        fig_box = px.box(
            filtered, x="booking_status", y="adr_inr", color="booking_status",
            title="ADR (INR) Distribution by Booking Status",
            labels={"adr_inr": "ADR (INR)", "booking_status": "Status"},
        )
        fig_box.update_layout(height=360, showlegend=False)
        st.plotly_chart(fig_box, width="stretch")

    elif page == "Insights":
        st.subheader("Dynamic Insights (Computed Live from Active Filters)")

        top_ch = filtered.groupby("channel_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        top_pol = filtered.groupby("policy_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        top_htl = filtered.groupby("hotel_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        top_season = filtered.groupby("season")["is_cancelled"].mean().mul(100).sort_values(ascending=False)

        avg_lead_cancel = filtered.loc[filtered["is_cancelled"] == 1, "lead_time_days"].mean()
        avg_lead_comp = filtered.loc[filtered["booking_status"] == "Completed", "lead_time_days"].mean()

        st.info(
            f"**Filtered Portfolio Snapshot:** **{total_bookings:,}** bookings | "
            f"**{cancel_rate:.1f}%** cancellation rate | "
            f"Realized revenue **{format_inr(realized_rev)}** | "
            f"Cancellation loss **{format_inr(cancel_loss)}** ({loss_rate:.1f}% of gross value)."
        )

        st.markdown(f"""
- **Highest-Risk Booking Channel:** **{top_ch.index[0]}** at **{top_ch.iloc[0]:.1f}%** cancellation rate, compared to **{top_ch.index[-1]}** at **{top_ch.iloc[-1]:.1f}%**.
- **Deposit Policy Spread:** **{top_pol.index[0]}** shows a **{top_pol.iloc[0]:.1f}%** cancellation rate vs. **{top_pol.index[-1]}** at **{top_pol.iloc[-1]:.1f}%**.
- **Lead-Time Contrast:** Cancelled bookings averaged **{(avg_lead_cancel if pd.notna(avg_lead_cancel) else 0):.1f} days** of lead time vs. **{(avg_lead_comp if pd.notna(avg_lead_comp) else 0):.1f} days** for completed stays.
- **Property Extremes:** **{top_htl.index[0]}** has the highest cancellation rate (**{top_htl.iloc[0]:.1f}%**), while **{top_htl.index[-1]}** has the lowest (**{top_htl.iloc[-1]:.1f}%**).
- **Seasonality Pattern:** **{top_season.index[0]}** records the highest cancellation rate (**{top_season.iloc[0]:.1f}%**) among active seasons in the filter window.
- **Guest Satisfaction (Completed Stays Only):** **{(f'{avg_sat:.2f} / 5.0' if avg_sat is not None else 'N/A (no completed stays in filter)')}**.
        """)

        st.markdown("### Practical Recommendations")
        st.markdown("""
1. **Shift long-lead flexible bookings to Partial Deposit:** Require a modest refundable deposit (20–25%) on bookings made 60+ days in advance via OTAs.
2. **Incentivize Direct Website & Mobile App bookings:** Lower OTA commission bleed (16–18%) and reduce cancellation risk with member perks or small direct-booking discounts.
3. **Use targeted confirmation nudges:** Trigger automated reminders 7 days and 48 hours before arrival for high-lead *Pay at Hotel* reservations.
        """)
        st.caption("Disclaimer: Metrics describe synthetic data relationships generated with SEED=42 and must not be used to make decisions about real individuals.")

    else:
        st.subheader("Filtered Reservation Data Explorer")
        display_cols = [
            "booking_id", "checkin_date", "hotel_name", "city", "hotel_type",
            "room_type_name", "channel_name", "policy_name", "loyalty_tier",
            "lead_time_days", "total_nights", "adr_inr", "realized_revenue_inr",
            "cancellation_loss_inr", "booking_status", "guest_satisfaction_score",
        ]
        st.dataframe(filtered[display_cols].head(500), width="stretch", height=460)
        st.caption(f"Showing first {min(500, len(filtered)):,} of {len(filtered):,} filtered rows. Download exports all filtered rows.")

        csv_bytes = filtered[display_cols].to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Filtered Data (CSV)",
            data=csv_bytes,
            file_name="filtered_hotel_bookings.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
