"""Interactive Streamlit Web Dashboard — Meridian Grand Hospitality Group.

Luxury hospitality-themed revenue & cancellation intelligence dashboard.
Reads cleaned CSVs from data/clean/ using relative paths.
Every KPI, Plotly chart, insight card, what-if simulator, and downloadable
table updates dynamically with sidebar filters and handles empty results safely.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page Config & Brand Palette (Midnight Navy + Champagne Gold + Warm Ivory)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Meridian Grand | Hotel Cancellation Intelligence",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#0F2439"
NAVY_SOFT = "#1E3A5F"
GOLD = "#C59B4C"
TEAL = "#2A9D8F"
CORAL = "#D64550"
SLATE = "#64748B"
IVORY = "#FAF8F4"
BORDER = "#E7E2D8"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"

SEASON_MAP = {
    1: "Peak", 2: "Shoulder", 3: "Shoulder", 4: "Shoulder",
    5: "Peak", 6: "Peak", 7: "Monsoon/Off-Peak", 8: "Monsoon/Off-Peak",
    9: "Monsoon/Off-Peak", 10: "Shoulder", 11: "Peak", 12: "Peak",
}

BUCKET_ORDER = ["0-7 Days", "8-30 Days", "31-60 Days", "61-120 Days", "121+ Days"]


def inject_custom_css() -> None:
    """Apply bespoke luxury-hospitality styling across the dashboard."""
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

            html, body, [class*="css"] {{
                font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            }}

            .stApp {{
                background-color: {IVORY};
            }}

            /* Sidebar polish */
            section[data-testid="stSidebar"] {{
                background: linear-gradient(180deg, {NAVY} 0%, #152E47 100%);
                color: #F1F5F9;
            }}
            section[data-testid="stSidebar"] * {{
                color: #E2E8F0 !important;
            }}
            section[data-testid="stSidebar"] .stMultiSelect span[data-baseweb="tag"] {{
                background-color: rgba(197, 155, 76, 0.25) !important;
                border: 1px solid rgba(197, 155, 76, 0.55) !important;
                color: #FAF8F4 !important;
            }}
            section[data-testid="stSidebar"] hr {{
                border-color: rgba(255, 255, 255, 0.14) !important;
            }}
            .sidebar-brand {{
                padding: 0.4rem 0 0.8rem 0;
                border-bottom: 1px solid rgba(197, 155, 76, 0.35);
                margin-bottom: 1rem;
            }}
            .sidebar-brand-eyebrow {{
                font-size: 0.68rem;
                letter-spacing: 0.16em;
                text-transform: uppercase;
                color: {GOLD} !important;
                font-weight: 700;
            }}
            .sidebar-brand-title {{
                font-family: 'Playfair Display', Georgia, serif;
                font-size: 1.28rem;
                color: #FFFFFF !important;
                margin: 0.15rem 0 0 0;
                line-height: 1.2;
            }}
            .sidebar-coverage {{
                background: rgba(255, 255, 255, 0.07);
                border: 1px solid rgba(197, 155, 76, 0.35);
                border-radius: 10px;
                padding: 0.65rem 0.8rem;
                margin-top: 0.7rem;
                font-size: 0.78rem;
            }}

            /* Hero banner */
            .hero-banner {{
                background: linear-gradient(125deg, {NAVY} 0%, #1B3B5A 62%, #24476B 100%);
                border-radius: 16px;
                padding: 1.65rem 2rem;
                color: #FFFFFF;
                border: 1px solid rgba(197, 155, 76, 0.35);
                box-shadow: 0 12px 28px -12px rgba(15, 36, 57, 0.28);
                margin-bottom: 1.2rem;
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
                gap: 1rem;
            }}
            .hero-eyebrow {{
                font-size: 0.72rem;
                letter-spacing: 0.18em;
                text-transform: uppercase;
                color: {GOLD};
                font-weight: 700;
                margin-bottom: 0.25rem;
            }}
            .hero-title {{
                font-family: 'Playfair Display', Georgia, serif;
                font-size: 2rem;
                font-weight: 700;
                color: #FFFFFF;
                margin: 0;
                line-height: 1.15;
            }}
            .hero-subtitle {{
                font-size: 0.9rem;
                color: #CBD5E1;
                margin-top: 0.35rem;
            }}
            .hero-badges {{
                display: flex;
                gap: 0.55rem;
                flex-wrap: wrap;
            }}
            .hero-badge {{
                background: rgba(255, 255, 255, 0.10);
                border: 1px solid rgba(255, 255, 255, 0.20);
                border-radius: 999px;
                padding: 0.38rem 0.85rem;
                font-size: 0.76rem;
                color: #F8FAFC;
                font-weight: 500;
            }}
            .hero-badge-gold {{
                background: rgba(197, 155, 76, 0.20);
                border-color: rgba(197, 155, 76, 0.55);
                color: #FDE68A;
            }}

            /* Custom KPI Cards */
            .kpi-card {{
                background: #FFFFFF;
                border-radius: 14px;
                padding: 1.15rem 1.25rem;
                border: 1px solid {BORDER};
                border-top: 3px solid {NAVY};
                box-shadow: 0 4px 14px -6px rgba(15, 36, 57, 0.08);
                height: 100%;
                transition: transform 0.15s ease, box-shadow 0.15s ease;
            }}
            .kpi-card:hover {{
                transform: translateY(-2px);
                box-shadow: 0 10px 22px -10px rgba(15, 36, 57, 0.16);
            }}
            .kpi-card.gold {{ border-top-color: {GOLD}; }}
            .kpi-card.teal {{ border-top-color: {TEAL}; }}
            .kpi-card.coral {{ border-top-color: {CORAL}; }}

            .kpi-label {{
                font-size: 0.73rem;
                font-weight: 700;
                letter-spacing: 0.09em;
                text-transform: uppercase;
                color: {SLATE};
                margin-bottom: 0.45rem;
            }}
            .kpi-value {{
                font-size: 1.85rem;
                font-weight: 700;
                color: {NAVY};
                line-height: 1.1;
                font-variant-numeric: tabular-nums;
            }}
            .kpi-meta {{
                display: inline-block;
                margin-top: 0.5rem;
                padding: 0.18rem 0.55rem;
                border-radius: 999px;
                font-size: 0.74rem;
                font-weight: 600;
                background: #F1F5F9;
                color: {NAVY_SOFT};
            }}
            .kpi-meta.danger {{
                background: #FEE2E2;
                color: #B91C1C;
            }}
            .kpi-meta.success {{
                background: #CCFBF1;
                color: #0F766E;
            }}
            .kpi-meta.gold {{
                background: #FEF3C7;
                color: #92400E;
            }}

            /* Section headers */
            .section-eyebrow {{
                font-size: 0.7rem;
                font-weight: 700;
                letter-spacing: 0.14em;
                text-transform: uppercase;
                color: {GOLD};
                margin-top: 0.6rem;
                margin-bottom: 0.1rem;
            }}
            .section-title {{
                font-family: 'Playfair Display', Georgia, serif;
                font-size: 1.38rem;
                font-weight: 700;
                color: {NAVY};
                margin-bottom: 0.75rem;
            }}

            /* Insight cards */
            .insight-card {{
                background: #FFFFFF;
                border-radius: 12px;
                padding: 1rem 1.2rem;
                border: 1px solid {BORDER};
                border-left: 4px solid {NAVY};
                box-shadow: 0 3px 10px -6px rgba(15, 36, 57, 0.08);
                margin-bottom: 0.8rem;
                height: 100%;
            }}
            .insight-card.danger {{ border-left-color: {CORAL}; }}
            .insight-card.success {{ border-left-color: {TEAL}; }}
            .insight-card.gold {{ border-left-color: {GOLD}; }}
            .insight-kicker {{
                font-size: 0.68rem;
                font-weight: 700;
                letter-spacing: 0.11em;
                text-transform: uppercase;
                color: {SLATE};
                margin-bottom: 0.25rem;
            }}
            .insight-headline {{
                font-size: 1.05rem;
                font-weight: 700;
                color: {NAVY};
                margin-bottom: 0.2rem;
            }}
            .insight-body {{
                font-size: 0.86rem;
                color: #334155;
                line-height: 1.45;
            }}

            /* Recovery simulator box */
            .sim-box {{
                background: linear-gradient(135deg, #FFFFFF 0%, #FFFBF0 100%);
                border: 1px solid rgba(197, 155, 76, 0.55);
                border-radius: 14px;
                padding: 1.2rem 1.4rem;
                margin-top: 0.5rem;
            }}
            .sim-result {{
                font-family: 'Playfair Display', Georgia, serif;
                font-size: 2rem;
                font-weight: 700;
                color: {TEAL};
                line-height: 1.1;
            }}

            /* Chart wrapper */
            div[data-testid="stPlotlyChart"] {{
                background: #FFFFFF;
                border: 1px solid {BORDER};
                border-radius: 14px;
                padding: 0.5rem 0.6rem 0.25rem 0.6rem;
                box-shadow: 0 4px 12px -8px rgba(15, 36, 57, 0.08);
            }}

            /* Hide default Streamlit footer noise */
            footer {{ visibility: hidden; }}
            .block-container {{ padding-top: 1.4rem; padding-bottom: 2.2rem; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_fig(fig: go.Figure, title: str, height: int = 370) -> go.Figure:
    """Apply consistent luxury-hospitality typography and layout to Plotly figures."""
    fig.update_layout(
        title=dict(text=title, font=dict(family="DM Sans, sans-serif", size=14, color=NAVY), x=0.02, y=0.96),
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="DM Sans, sans-serif", color="#1E293B", size=12),
        margin=dict(l=24, r=24, t=54, b=24),
        hoverlabel=dict(bgcolor=NAVY, font_color="#FFFFFF", font_size=12),
    )
    fig.update_xaxes(showgrid=False, linecolor=BORDER)
    fig.update_yaxes(gridcolor="#F1EFEA", zeroline=False)
    return fig


def render_kpi_card(label: str, value: str, meta: str, accent: str = "", meta_tone: str = "") -> None:
    st.markdown(
        f"""
        <div class="kpi-card {accent}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <span class="kpi-meta {meta_tone}">{meta}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_insight_card(kicker: str, headline: str, body: str, tone: str = "") -> None:
    st.markdown(
        f"""
        <div class="insight-card {tone}">
            <div class="insight-kicker">{kicker}</div>
            <div class="insight-headline">{headline}</div>
            <div class="insight-body">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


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
        .merge(
            guests[["guest_id", "loyalty_tier", "guest_segment", "country", "city_tier", "previous_cancellations"]],
            on="guest_id",
            how="left",
        )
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
        labels=BUCKET_ORDER,
    ).astype(str)
    return df


def format_inr(value: float) -> str:
    """Format INR values compactly in Cr / L for KPI cards."""
    if abs(value) >= 1e7:
        return f"₹{value / 1e7:,.2f} Cr"
    if abs(value) >= 1e5:
        return f"₹{value / 1e5:,.2f} L"
    return f"₹{value:,.0f}"


def main() -> None:
    inject_custom_css()
    df = load_data()

    # -----------------------------------------------------------------------
    # Sidebar Navigation & Filters
    # -----------------------------------------------------------------------
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-brand-eyebrow">Meridian Grand</div>
                <div class="sidebar-brand-title">Revenue &amp; Cancellation Intelligence</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Dashboard View",
            ["Executive Overview", "Drivers & Economics", "Insights & Simulator", "Data Explorer"],
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown("##### Filter Portfolio")

        min_date = df["checkin_dt"].min().date()
        max_date = df["checkin_dt"].max().date()
        date_range = st.date_input(
            "Check-In Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )

        cities = sorted(df["city"].dropna().unique())
        sel_cities = st.multiselect("City", cities, default=cities)

        hotel_types = sorted(df["hotel_type"].dropna().unique())
        sel_hotel_types = st.multiselect("Hotel Type", hotel_types, default=hotel_types)

        channels = sorted(df["channel_name"].dropna().unique())
        sel_channels = st.multiselect("Booking Channel", channels, default=channels)

        policies = sorted(df["policy_name"].dropna().unique())
        sel_policies = st.multiselect("Deposit Policy", policies, default=policies)

        loyalty_tiers = sorted(df["loyalty_tier"].dropna().unique())
        sel_loyalty = st.multiselect("Loyalty Tier", loyalty_tiers, default=loyalty_tiers)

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

    coverage_pct = (len(filtered) / len(df) * 100) if len(df) else 0.0
    n_hotels = filtered["hotel_id"].nunique() if not filtered.empty else 0

    with st.sidebar:
        st.markdown(
            f"""
            <div class="sidebar-coverage">
                <strong style="color:#FDE68A !important;">Active Slice:</strong> {len(filtered):,} / {len(df):,} bookings ({coverage_pct:.1f}%)<br/>
                <strong style="color:#FDE68A !important;">Properties:</strong> {n_hotels} of {df['hotel_id'].nunique()} hotels
            </div>
            """,
            unsafe_allow_html=True,
        )

    # -----------------------------------------------------------------------
    # Hero Banner
    # -----------------------------------------------------------------------
    st.markdown(
        f"""
        <div class="hero-banner">
            <div>
                <div class="hero-eyebrow">Meridian Grand Hospitality Group &bull; Analytics Suite</div>
                <h1 class="hero-title">Hotel Booking &amp; Cancellation Analysis</h1>
                <div class="hero-subtitle">Interactive revenue-leakage diagnostics across channels, deposit policies, lead times, and properties.</div>
            </div>
            <div class="hero-badges">
                <span class="hero-badge">{n_hotels} Properties</span>
                <span class="hero-badge">{start_d.strftime('%b %Y')} &ndash; {end_d.strftime('%b %Y')}</span>
                <span class="hero-badge hero-badge-gold">Synthetic Data &bull; SEED=42</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty:
        st.warning("No bookings match your active filters. Please adjust the sidebar selections to restore results.")
        return

    # Core KPI calculations (zero-division safe)
    total_bookings = len(filtered)
    cancelled_count = int((filtered["booking_status"] == "Cancelled").sum())
    completed_count = int((filtered["booking_status"] == "Completed").sum())
    noshow_count = int((filtered["booking_status"] == "No-Show").sum())
    cancel_rate = (cancelled_count / total_bookings * 100) if total_bookings else 0.0
    total_nights = filtered["total_nights"].sum()
    gross_val = filtered["total_booking_value_inr"].sum()
    commission = filtered["commission_inr"].sum()
    adr = (gross_val / total_nights) if total_nights else 0.0
    net_adr = ((gross_val - commission) / total_nights) if total_nights else 0.0
    realized_rev = filtered["realized_revenue_inr"].sum()
    cancel_loss = filtered["cancellation_loss_inr"].sum()
    loss_rate = (cancel_loss / gross_val * 100) if gross_val else 0.0
    sat_vals = filtered.loc[filtered["booking_status"] == "Completed", "guest_satisfaction_score"].dropna()
    avg_sat = sat_vals.mean() if not sat_vals.empty else None

    # -----------------------------------------------------------------------
    # PAGE 1: Executive Overview
    # -----------------------------------------------------------------------
    if page == "Executive Overview":
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            render_kpi_card(
                "Total Reservations",
                f"{total_bookings:,}",
                f"{completed_count:,} completed &bull; {noshow_count:,} no-show",
                accent="",
            )
        with c2:
            render_kpi_card(
                "Cancellation Rate",
                f"{cancel_rate:.1f}%",
                f"{cancelled_count:,} cancelled bookings",
                accent="coral",
                meta_tone="danger",
            )
        with c3:
            render_kpi_card(
                "Realized Revenue",
                format_inr(realized_rev),
                f"Gross ADR ₹{adr:,.0f} &bull; Net ₹{net_adr:,.0f}",
                accent="teal",
                meta_tone="success",
            )
        with c4:
            render_kpi_card(
                "Cancellation Loss",
                format_inr(cancel_loss),
                f"{loss_rate:.1f}% of gross value",
                accent="gold",
                meta_tone="gold",
            )

        st.markdown('<div class="section-eyebrow">Booking Momentum</div><div class="section-title">Portfolio Trend &amp; Status Composition</div>', unsafe_allow_html=True)

        col_l, col_r = st.columns((1.45, 1))
        with col_l:
            monthly = (
                filtered.groupby("year_month", as_index=False)
                .agg(bookings=("booking_id", "count"), cancel_rate=("is_cancelled", lambda s: s.mean() * 100))
                .sort_values("year_month")
            )
            fig_trend = go.Figure()
            fig_trend.add_bar(x=monthly["year_month"], y=monthly["bookings"], name="Bookings", marker_color=NAVY_SOFT, opacity=0.9)
            fig_trend.add_scatter(
                x=monthly["year_month"],
                y=monthly["cancel_rate"],
                name="Cancel Rate (%)",
                yaxis="y2",
                mode="lines+markers",
                line=dict(color=CORAL, width=2.8),
                marker=dict(size=6, color=GOLD, line=dict(color=CORAL, width=1.5)),
            )
            fig_trend = style_fig(fig_trend, "Monthly Booking Volume & Cancellation Rate", height=390)
            fig_trend.update_layout(
                yaxis=dict(title="Bookings"),
                yaxis2=dict(title="Cancel Rate (%)", overlaying="y", side="right", rangemode="tozero", showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
            )
            st.plotly_chart(fig_trend, width="stretch")

        with col_r:
            status_df = filtered["booking_status"].value_counts().reset_index()
            status_df.columns = ["booking_status", "count"]
            color_map = {
                "Completed": TEAL,
                "Cancelled": CORAL,
                "No-Show": GOLD,
                "Confirmed": NAVY_SOFT,
                "Checked-In": "#6366F1",
            }
            fig_status = px.pie(
                status_df,
                names="booking_status",
                values="count",
                hole=0.60,
                color="booking_status",
                color_discrete_map=color_map,
            )
            fig_status.update_traces(textposition="outside", textinfo="percent+label")
            fig_status.add_annotation(
                text=f"<b>{total_bookings:,}</b><br><span style='font-size:11px;color:#64748B'>bookings</span>",
                x=0.5, y=0.5, showarrow=False, font=dict(size=18, color=NAVY),
            )
            fig_status = style_fig(fig_status, "Reservation Status Mix", height=390)
            fig_status.update_layout(showlegend=False)
            st.plotly_chart(fig_status, width="stretch")

        st.markdown('<div class="section-eyebrow">Segment Risk</div><div class="section-title">Channel, Policy &amp; Property Risk Matrix</div>', unsafe_allow_html=True)

        col_b1, col_b2 = st.columns(2)
        with col_b1:
            ch_df = (
                filtered.groupby("channel_name", as_index=False)
                .agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100), bookings=("booking_id", "count"))
                .sort_values("cancel_rate", ascending=True)
            )
            fig_ch = px.bar(
                ch_df, x="cancel_rate", y="channel_name", orientation="h", text_auto=".1f",
                labels={"cancel_rate": "Cancellation Rate (%)", "channel_name": ""},
                color="cancel_rate",
                color_continuous_scale=[[0, TEAL], [0.5, GOLD], [1, CORAL]],
            )
            fig_ch = style_fig(fig_ch, "Cancellation Rate (%) by Booking Channel", height=340)
            fig_ch.update_layout(coloraxis_showscale=False)
            st.plotly_chart(fig_ch, width="stretch")

        with col_b2:
            prop_df = (
                filtered.groupby(["hotel_name", "hotel_type"], as_index=False)
                .agg(
                    bookings=("booking_id", "count"),
                    adr=("adr_inr", "mean"),
                    cancel_rate=("is_cancelled", lambda s: s.mean() * 100),
                    cancel_loss=("cancellation_loss_inr", "sum"),
                )
            )
            fig_bubble = px.scatter(
                prop_df, x="adr", y="cancel_rate", size="bookings", color="hotel_type",
                hover_name="hotel_name",
                color_discrete_sequence=[NAVY_SOFT, GOLD, TEAL, CORAL],
                labels={"adr": "Average Daily Rate (₹)", "cancel_rate": "Cancel Rate (%)", "hotel_type": "Type"},
                size_max=34,
            )
            fig_bubble = style_fig(fig_bubble, "Property Positioning: ADR vs. Cancellation Risk", height=340)
            fig_bubble.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1))
            st.plotly_chart(fig_bubble, width="stretch")

    # -----------------------------------------------------------------------
    # PAGE 2: Drivers & Economics
    # -----------------------------------------------------------------------
    elif page == "Drivers & Economics":
        st.markdown('<div class="section-eyebrow">Diagnostic Deep-Dive</div><div class="section-title">Cancellation Drivers &amp; Commission Economics</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            lt_df = (
                filtered.groupby("lead_time_bucket", as_index=False)
                .agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100), bookings=("booking_id", "count"))
            )
            lt_df["order"] = lt_df["lead_time_bucket"].map({b: i for i, b in enumerate(BUCKET_ORDER)})
            lt_df = lt_df.sort_values("order")
            fig_lt = px.bar(
                lt_df, x="lead_time_bucket", y="cancel_rate", text_auto=".1f",
                labels={"lead_time_bucket": "Lead Time Bucket", "cancel_rate": "Cancel Rate (%)"},
                color="cancel_rate",
                color_continuous_scale=[[0, TEAL], [0.55, GOLD], [1, CORAL]],
            )
            fig_lt = style_fig(fig_lt, "Cancellation Rate (%) by Lead-Time Bucket", height=360)
            fig_lt.update_layout(coloraxis_showscale=False)
            st.plotly_chart(fig_lt, width="stretch")

        with c2:
            heat = filtered.pivot_table(index="policy_name", columns="lead_time_bucket", values="is_cancelled", aggfunc="mean") * 100
            cols = [b for b in BUCKET_ORDER if b in heat.columns]
            heat = heat[cols]
            fig_heat = px.imshow(
                heat, text_auto=".1f", aspect="auto",
                color_continuous_scale=[[0, "#E6F4F1"], [0.45, "#FDE68A"], [1, CORAL]],
                labels={"color": "Cancel %"},
            )
            fig_heat = style_fig(fig_heat, "Risk Heatmap: Deposit Policy × Lead Time", height=360)
            st.plotly_chart(fig_heat, width="stretch")

        c3, c4 = st.columns(2)
        with c3:
            econ = (
                filtered.groupby("channel_name", as_index=False)
                .agg(
                    gross=("total_booking_value_inr", "sum"),
                    comm=("commission_inr", "sum"),
                    nights=("total_nights", "sum"),
                )
            )
            econ["Gross ADR"] = econ["gross"] / econ["nights"].replace(0, pd.NA)
            econ["Net ADR"] = (econ["gross"] - econ["comm"]) / econ["nights"].replace(0, pd.NA)
            econ_melt = econ.melt(id_vars="channel_name", value_vars=["Gross ADR", "Net ADR"], var_name="Metric", value_name="INR")
            fig_adr = px.bar(
                econ_melt, x="channel_name", y="INR", color="Metric", barmode="group",
                color_discrete_map={"Gross ADR": NAVY_SOFT, "Net ADR": GOLD},
                labels={"channel_name": "", "INR": "ADR (₹ / night)"},
            )
            fig_adr = style_fig(fig_adr, "Gross vs. Net ADR After Channel Commission", height=360)
            fig_adr.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1))
            st.plotly_chart(fig_adr, width="stretch")

        with c4:
            loy_order = ["None", "Silver", "Gold", "Platinum"]
            loy_df = (
                filtered.groupby("loyalty_tier", as_index=False)
                .agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100), sat=("guest_satisfaction_score", "mean"))
            )
            loy_df["order"] = loy_df["loyalty_tier"].map({k: i for i, k in enumerate(loy_order)})
            loy_df = loy_df.sort_values("order")
            fig_loy = px.bar(
                loy_df, x="loyalty_tier", y="cancel_rate", text_auto=".1f",
                color="loyalty_tier",
                color_discrete_sequence=[CORAL, GOLD, NAVY_SOFT, TEAL],
                labels={"loyalty_tier": "Loyalty Tier", "cancel_rate": "Cancel Rate (%)"},
            )
            fig_loy = style_fig(fig_loy, "Cancellation Rate (%) by Guest Loyalty Tier", height=360)
            fig_loy.update_layout(showlegend=False)
            st.plotly_chart(fig_loy, width="stretch")

        hotel_df = (
            filtered.groupby("hotel_name", as_index=False)
            .agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100), realized_rev=("realized_revenue_inr", "sum"))
            .sort_values("cancel_rate", ascending=True)
        )
        avg_rate = hotel_df["cancel_rate"].mean()
        fig_htl = px.bar(
            hotel_df, x="cancel_rate", y="hotel_name", orientation="h", text_auto=".1f",
            labels={"cancel_rate": "Cancellation Rate (%)", "hotel_name": ""},
            color="cancel_rate",
            color_continuous_scale=[[0, TEAL], [0.5, GOLD], [1, CORAL]],
        )
        fig_htl.add_vline(x=avg_rate, line_dash="dash", line_color=NAVY, annotation_text=f"Avg {avg_rate:.1f}%", annotation_position="top right")
        fig_htl = style_fig(fig_htl, "All Properties Ranked by Cancellation Rate (%)", height=430)
        fig_htl.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_htl, width="stretch")

    # -----------------------------------------------------------------------
    # PAGE 3: Insights & Revenue Recovery Simulator
    # -----------------------------------------------------------------------
    elif page == "Insights & Simulator":
        st.markdown('<div class="section-eyebrow">Live Diagnostics</div><div class="section-title">Executive Risk &amp; Opportunity Cards</div>', unsafe_allow_html=True)

        top_ch = filtered.groupby("channel_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        top_pol = filtered.groupby("policy_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        top_htl = filtered.groupby("hotel_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        avg_lead_cancel = filtered.loc[filtered["is_cancelled"] == 1, "lead_time_days"].mean()
        avg_lead_comp = filtered.loc[filtered["booking_status"] == "Completed", "lead_time_days"].mean()

        r1, r2 = st.columns(2)
        with r1:
            render_insight_card(
                "Highest-Risk Channel",
                f"{top_ch.index[0]} ({top_ch.iloc[0]:.1f}%)",
                f"Cancels markedly faster than <b>{top_ch.index[-1]}</b> ({top_ch.iloc[-1]:.1f}%). Prioritizing direct conversion reduces both churn and commission drag.",
                tone="danger",
            )
            render_insight_card(
                "Lead-Time Separation",
                f"{(avg_lead_cancel if pd.notna(avg_lead_cancel) else 0):.1f} vs. {(avg_lead_comp if pd.notna(avg_lead_comp) else 0):.1f} days",
                "Cancelled reservations were booked noticeably further in advance than completed stays — making 60+ day horizons the prime deposit-policy target.",
                tone="gold",
            )
        with r2:
            render_insight_card(
                "Policy Spread",
                f"{top_pol.index[0]} ({top_pol.iloc[0]:.1f}%)",
                f"Compared against <b>{top_pol.index[-1]}</b> ({top_pol.iloc[-1]:.1f}%). Shifting high-lead flexible stays to partial deposits protects inventory.",
                tone="danger",
            )
            sat_txt = f"{avg_sat:.2f} / 5.0" if avg_sat is not None else "N/A"
            render_insight_card(
                "Property Leader & Guest Experience",
                f"{top_htl.index[-1]} ({top_htl.iloc[-1]:.1f}%)",
                f"Lowest cancellation rate in the active filter slice. Portfolio completed-stay satisfaction stands at <b>{sat_txt}</b>.",
                tone="success",
            )

        # Unique Interactive Feature: What-If Revenue Recovery Simulator
        st.markdown('<div class="section-eyebrow">Interactive Scenario</div><div class="section-title">What-If Cancellation Recovery Simulator</div>', unsafe_allow_html=True)

        sim_col1, sim_col2 = st.columns((1.15, 1))
        with sim_col1:
            reduction_pp = st.slider(
                "Target reduction in cancellation rate (percentage points)",
                min_value=1.0,
                max_value=min(20.0, max(1.0, round(cancel_rate, 1))),
                value=min(5.0, max(1.0, round(cancel_rate, 1))),
                step=0.5,
            )
            st.caption(
                "Estimates incremental revenue recovered if targeted deposit rules, direct-booking incentives, "
                "and 48-hour confirmation nudges convert a share of currently cancelled bookings into completed stays."
            )
        with sim_col2:
            avg_loss_per_cancel = (cancel_loss / cancelled_count) if cancelled_count else 0.0
            saved_bookings = int(round(total_bookings * (reduction_pp / 100.0)))
            saved_bookings = min(saved_bookings, cancelled_count)
            recovered_revenue = saved_bookings * avg_loss_per_cancel
            new_rate = max(0.0, cancel_rate - reduction_pp)
            st.markdown(
                f"""
                <div class="sim-box">
                    <div class="kpi-label">Estimated Revenue Recovered</div>
                    <div class="sim-result">{format_inr(recovered_revenue)}</div>
                    <div style="font-size:0.86rem;color:#334155;margin-top:0.35rem;">
                        <strong>{saved_bookings:,}</strong> stays saved &bull; New cancel rate: <strong>{new_rate:.1f}%</strong>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.caption("Disclaimer: Scenario estimates use synthetic data (SEED=42) averages and are for educational analytics illustration only.")

    # -----------------------------------------------------------------------
    # PAGE 4: Data Explorer
    # -----------------------------------------------------------------------
    else:
        st.markdown('<div class="section-eyebrow">Granular Inspection</div><div class="section-title">Filtered Reservation Explorer</div>', unsafe_allow_html=True)

        search_q = st.text_input("Search by Booking ID, Hotel Name, or Channel", placeholder="e.g., BK000120 or Backwater or Booking.com")
        explorer_df = filtered.copy()
        if search_q.strip():
            q = search_q.strip().lower()
            explorer_df = explorer_df[
                explorer_df["booking_id"].str.lower().str.contains(q, na=False)
                | explorer_df["hotel_name"].str.lower().str.contains(q, na=False)
                | explorer_df["channel_name"].str.lower().str.contains(q, na=False)
            ]

        display_cols = [
            "booking_id", "checkin_date", "hotel_name", "city", "hotel_type",
            "room_type_name", "channel_name", "policy_name", "loyalty_tier",
            "lead_time_days", "total_nights", "adr_inr", "realized_revenue_inr",
            "cancellation_loss_inr", "booking_status", "guest_satisfaction_score",
        ]
        st.dataframe(
            explorer_df[display_cols].head(500),
            width="stretch",
            height=460,
            column_config={
                "adr_inr": st.column_config.NumberColumn("ADR (₹)", format="₹%.0f"),
                "realized_revenue_inr": st.column_config.NumberColumn("Realized (₹)", format="₹%.0f"),
                "cancellation_loss_inr": st.column_config.NumberColumn("Cancel Loss (₹)", format="₹%.0f"),
                "guest_satisfaction_score": st.column_config.ProgressColumn("Satisfaction", min_value=1.0, max_value=5.0, format="%.1f / 5"),
            },
        )
        st.caption(f"Showing first {min(500, len(explorer_df)):,} of {len(explorer_df):,} matching bookings.")

        csv_bytes = explorer_df[display_cols].to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Matching Rows (CSV)",
            data=csv_bytes,
            file_name="meridian_grand_filtered_bookings.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
