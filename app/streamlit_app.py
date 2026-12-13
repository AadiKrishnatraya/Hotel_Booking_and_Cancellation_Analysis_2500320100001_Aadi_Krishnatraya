"""Interactive Streamlit Web Dashboard — Meridian Grand Hospitality Group.

Signature luxury-hospitality UI built with pure st.html() blocks (never raw
Markdown HTML) so CSS and layout render identically locally and on Streamlit
Community Cloud. Zero real PII; synthetic data generated with SEED = 42.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page Config & Brand Palette
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Meridian Grand | Hotel Cancellation Intelligence",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#0D2137"
NAVY_SOFT = "#1A3A5C"
GOLD = "#B8893A"
GOLD_LIGHT = "#F5E9D3"
TEAL = "#1F8A7E"
CORAL = "#C83E4D"
SLATE = "#64748B"
IVORY = "#F7F4EE"
BORDER = "#E6DFD3"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"

SEASON_MAP = {
    1: "Peak", 2: "Shoulder", 3: "Shoulder", 4: "Shoulder",
    5: "Peak", 6: "Peak", 7: "Monsoon/Off-Peak", 8: "Monsoon/Off-Peak",
    9: "Monsoon/Off-Peak", 10: "Shoulder", 11: "Peak", 12: "Peak",
}

BUCKET_ORDER = ["0-7 Days", "8-30 Days", "31-60 Days", "61-120 Days", "121+ Days"]


def inject_custom_css() -> None:
    """Inject clean, high-contrast hospitality CSS via st.html() (no Markdown)."""
    st.html(
        f"""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
html, body, .stApp {{
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: {NAVY};
}}
.stApp {{
    background-color: {IVORY};
    background-image: radial-gradient(rgba(13, 33, 55, 0.045) 1px, transparent 1px);
    background-size: 22px 22px;
}}
.block-container {{
    padding-top: 1.25rem;
    padding-bottom: 2.4rem;
    max-width: 1440px;
}}
footer {{ visibility: hidden; }}
/* Sidebar: midnight navy with selective readable text styling */
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, {NAVY} 0%, #122B46 100%);
    border-right: 1px solid rgba(184, 137, 58, 0.35);
}}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] h4,
section[data-testid="stSidebar"] h5,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label p {{
    color: #F1F5F9 !important;
}}
section[data-testid="stSidebar"] hr {{
    border-color: rgba(184, 137, 58, 0.25) !important;
}}
section[data-testid="stSidebar"] .stMultiSelect span[data-baseweb="tag"] {{
    background-color: rgba(184, 137, 58, 0.28) !important;
    border: 1px solid rgba(184, 137, 58, 0.65) !important;
    color: #FFFFFF !important;
}}
.sidebar-brand {{
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding-bottom: 0.85rem;
    margin-bottom: 0.9rem;
    border-bottom: 1px solid rgba(184, 137, 58, 0.38);
}}
.monogram {{
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background: linear-gradient(135deg, {GOLD} 0%, #D9B468 100%);
    color: {NAVY};
    font-family: 'Playfair Display', Georgia, serif;
    font-weight: 700;
    font-size: 1.05rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
}}
.sidebar-eyebrow {{
    font-size: 0.65rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #E2C07E;
    font-weight: 700;
}}
.sidebar-title {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 1.06rem;
    color: #FFFFFF;
    line-height: 1.15;
    margin-top: 0.1rem;
}}
.sidebar-pulse {{
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(184, 137, 58, 0.42);
    border-radius: 11px;
    padding: 0.75rem 0.85rem;
    margin-top: 0.8rem;
    color: #E2E8F0;
    font-size: 0.78rem;
    line-height: 1.55;
}}
.sidebar-pulse strong {{ color: #F5E0A9; }}
/* Hero Banner */
.hero {{
    background: linear-gradient(120deg, {NAVY} 0%, #153454 58%, #1E466C 100%);
    border-radius: 18px;
    padding: 1.55rem 2rem;
    border: 1px solid rgba(184, 137, 58, 0.45);
    box-shadow: 0 16px 32px -18px rgba(13, 33, 55, 0.42);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1.2rem;
    margin-bottom: 0.35rem;
}}
.hero-accent-line {{
    height: 3px;
    width: 100%;
    background: linear-gradient(90deg, transparent 0%, {GOLD} 25%, #E7C983 50%, {GOLD} 75%, transparent 100%);
    border-radius: 999px;
    margin-bottom: 1.15rem;
    opacity: 0.85;
}}
.hero-eyebrow {{
    font-size: 0.7rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #E2C07E;
    font-weight: 700;
    margin-bottom: 0.25rem;
}}
.hero-title {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 1.95rem;
    font-weight: 700;
    color: #FFFFFF;
    margin: 0;
    line-height: 1.12;
}}
.hero-sub {{
    font-size: 0.88rem;
    color: #CBD5E1;
    margin-top: 0.35rem;
}}
.hero-stats {{
    display: flex;
    gap: 0.65rem;
    flex-wrap: wrap;
}}
.hero-stat-pill {{
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 12px;
    padding: 0.55rem 0.9rem;
    min-width: 106px;
}}
.hero-stat-pill.gold {{
    background: rgba(184, 137, 58, 0.22);
    border-color: rgba(226, 192, 126, 0.55);
}}
.hero-stat-k {{
    font-size: 0.64rem;
    text-transform: uppercase;
    letter-spacing: 0.11em;
    color: #CBD5E1;
    font-weight: 600;
}}
.hero-stat-v {{
    font-size: 0.98rem;
    color: #FFFFFF;
    font-weight: 700;
    margin-top: 0.1rem;
}}
/* KPI Cards */
.kpi-card {{
    background: #FFFFFF;
    border-radius: 15px;
    padding: 1.1rem 1.25rem;
    border: 1px solid {BORDER};
    border-top: 4px solid {NAVY};
    box-shadow: 0 6px 18px -10px rgba(13, 33, 55, 0.14);
    height: 100%;
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}}
.kpi-card:hover {{
    transform: translateY(-3px);
    box-shadow: 0 12px 26px -12px rgba(13, 33, 55, 0.22);
}}
.kpi-card.coral {{ border-top-color: {CORAL}; }}
.kpi-card.teal {{ border-top-color: {TEAL}; }}
.kpi-card.gold {{ border-top-color: {GOLD}; }}
.kpi-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.5rem;
}}
.kpi-label {{
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: {SLATE};
}}
.kpi-icon {{
    width: 30px;
    height: 30px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.95rem;
    background: #EEF2F6;
}}
.kpi-icon.coral {{ background: #FDECEE; }}
.kpi-icon.teal {{ background: #E6F4F2; }}
.kpi-icon.gold {{ background: #FAF1DF; }}
.kpi-value {{
    font-size: 1.85rem;
    font-weight: 700;
    color: {NAVY};
    line-height: 1.08;
    font-variant-numeric: tabular-nums;
}}
.kpi-pill {{
    display: inline-block;
    margin-top: 0.5rem;
    padding: 0.2rem 0.6rem;
    border-radius: 999px;
    font-size: 0.73rem;
    font-weight: 600;
    background: #F1F5F9;
    color: {NAVY_SOFT};
}}
.kpi-pill.danger {{ background: #FEE2E2; color: #991B1B; }}
.kpi-pill.success {{ background: #CCFBF1; color: #115E59; }}
.kpi-pill.gold {{ background: #FEF3C7; color: #92400E; }}
/* Revenue Integrity Meter */
.meter-card {{
    background: #FFFFFF;
    border: 1px solid {BORDER};
    border-radius: 14px;
    padding: 0.95rem 1.25rem;
    margin-top: 0.85rem;
    margin-bottom: 0.4rem;
    box-shadow: 0 4px 12px -8px rgba(13, 33, 55, 0.1);
}}
.meter-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 0.55rem;
    font-size: 0.8rem;
}}
.meter-track {{
    width: 100%;
    height: 12px;
    border-radius: 999px;
    background: #ECE7DC;
    overflow: hidden;
    display: flex;
}}
.meter-seg-realized {{ background: {TEAL}; height: 100%; }}
.meter-seg-retained {{ background: {GOLD}; height: 100%; }}
.meter-seg-lost {{ background: {CORAL}; height: 100%; }}
/* Section Headers */
.sec-head {{
    display: flex;
    align-items: baseline;
    gap: 0.7rem;
    margin-top: 1.05rem;
    margin-bottom: 0.65rem;
    padding-bottom: 0.35rem;
    border-bottom: 1px solid {BORDER};
}}
.sec-num {{
    font-size: 0.72rem;
    font-weight: 700;
    color: {GOLD};
    letter-spacing: 0.12em;
    background: {GOLD_LIGHT};
    padding: 0.18rem 0.52rem;
    border-radius: 6px;
}}
.sec-title {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 1.32rem;
    font-weight: 700;
    color: {NAVY};
}}
/* Insight Cards */
.insight-card {{
    background: #FFFFFF;
    border: 1px solid {BORDER};
    border-left: 4px solid {NAVY};
    border-radius: 13px;
    padding: 1.05rem 1.25rem;
    box-shadow: 0 5px 14px -9px rgba(13, 33, 55, 0.14);
    margin-bottom: 0.8rem;
    height: 100%;
}}
.insight-card.danger {{ border-left-color: {CORAL}; }}
.insight-card.success {{ border-left-color: {TEAL}; }}
.insight-card.gold {{ border-left-color: {GOLD}; }}
.insight-kicker {{
    font-size: 0.67rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: {SLATE};
    margin-bottom: 0.25rem;
}}
.insight-head {{
    font-size: 1.06rem;
    font-weight: 700;
    color: {NAVY};
    margin-bottom: 0.22rem;
}}
.insight-body {{
    font-size: 0.86rem;
    color: #334155;
    line-height: 1.48;
}}
/* Simulator Panel */
.sim-card {{
    background: linear-gradient(135deg, #FFFFFF 0%, #FDF8EE 100%);
    border: 1px solid rgba(184, 137, 58, 0.6);
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    box-shadow: 0 10px 24px -14px rgba(184, 137, 58, 0.35);
}}
.sim-big {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2.15rem;
    font-weight: 700;
    color: {TEAL};
    line-height: 1.08;
}}
.sim-sub-grid {{
    display: flex;
    gap: 1.1rem;
    margin-top: 0.65rem;
    flex-wrap: wrap;
    font-size: 0.82rem;
    color: #334155;
}}
/* Chart container polish */
div[data-testid="stPlotlyChart"] {{
    background: #FFFFFF;
    border: 1px solid {BORDER};
    border-radius: 15px;
    padding: 0.45rem 0.55rem 0.2rem 0.55rem;
    box-shadow: 0 6px 16px -12px rgba(13, 33, 55, 0.14);
}}
</style>"""
    )


def section_header(num: str, title: str) -> None:
    st.html(
        f'<div class="sec-head">'
        f'<span class="sec-num">{num}</span>'
        f'<span class="sec-title">{title}</span>'
        f'</div>'
    )


def kpi_card(label: str, value: str, meta: str, icon: str, accent: str = "", pill_tone: str = "") -> None:
    st.html(
        f'<div class="kpi-card {accent}">'
        f'<div class="kpi-top"><span class="kpi-label">{label}</span><span class="kpi-icon {accent}">{icon}</span></div>'
        f'<div class="kpi-value">{value}</div>'
        f'<span class="kpi-pill {pill_tone}">{meta}</span>'
        f'</div>'
    )


def insight_card(kicker: str, headline: str, body: str, tone: str = "") -> None:
    st.html(
        f'<div class="insight-card {tone}">'
        f'<div class="insight-kicker">{kicker}</div>'
        f'<div class="insight-head">{headline}</div>'
        f'<div class="insight-body">{body}</div>'
        f'</div>'
    )


def style_fig(fig: go.Figure, title: str, height: int = 370) -> go.Figure:
    """Apply consistent editorial hospitality theme to Plotly figures."""
    fig.update_layout(
        title=dict(text=title, font=dict(family="DM Sans, sans-serif", size=14, color=NAVY), x=0.02, y=0.96),
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="DM Sans, sans-serif", color="#1E293B", size=12),
        margin=dict(l=22, r=22, t=54, b=22),
        hoverlabel=dict(bgcolor=NAVY, font_color="#FFFFFF", font_size=12),
    )
    fig.update_xaxes(showgrid=False, linecolor=BORDER)
    fig.update_yaxes(gridcolor="#F1EDE5", zeroline=False)
    return fig


def format_inr(value: float) -> str:
    """Format INR values compactly in Cr / L."""
    if abs(value) >= 1e7:
        return f"₹{value / 1e7:,.2f} Cr"
    if abs(value) >= 1e5:
        return f"₹{value / 1e5:,.2f} L"
    return f"₹{value:,.0f}"


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load and merge cleaned relational CSVs from data/clean/."""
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


def main() -> None:
    inject_custom_css()
    df = load_data()

    # -----------------------------------------------------------------------
    # Sidebar Navigation & Filters
    # -----------------------------------------------------------------------
    with st.sidebar:
        st.html(
            '<div class="sidebar-brand">'
            '<div class="monogram">MG</div>'
            '<div><div class="sidebar-eyebrow">Meridian Grand</div>'
            '<div class="sidebar-title">Hospitality Analytics</div></div>'
            '</div>'
        )
        page = st.radio(
            "Navigate",
            ["Executive Overview", "Drivers & Economics", "Insights & Simulator", "Data Explorer"],
            label_visibility="collapsed",
        )
        st.divider()
        st.markdown("##### Filter Portfolio")

        min_date = df["checkin_dt"].min().date()
        max_date = df["checkin_dt"].max().date()
        date_range = st.date_input("Check-In Date Range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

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
        st.html(
            f'<div class="sidebar-pulse">'
            f'<strong>Active Slice:</strong> {len(filtered):,} / {len(df):,} ({coverage_pct:.1f}%)<br/>'
            f'<strong>Properties:</strong> {n_hotels} of {df["hotel_id"].nunique()} hotels<br/>'
            f'<strong>Window:</strong> {start_d.strftime("%b %y")} &ndash; {end_d.strftime("%b %y")}'
            f'</div>'
        )

    # -----------------------------------------------------------------------
    # Hero Banner
    # -----------------------------------------------------------------------
    st.html(
        f'<div class="hero">'
        f'<div>'
        f'<div class="hero-eyebrow">Meridian Grand Hospitality Group &bull; Revenue Intelligence</div>'
        f'<h1 class="hero-title">Hotel Booking &amp; Cancellation Analysis</h1>'
        f'<div class="hero-sub">Real-time diagnostics across channels, deposit policies, lead times, and 12 properties.</div>'
        f'</div>'
        f'<div class="hero-stats">'
        f'<div class="hero-stat-pill"><div class="hero-stat-k">Properties</div><div class="hero-stat-v">{n_hotels} Active</div></div>'
        f'<div class="hero-stat-pill"><div class="hero-stat-k">Date Span</div><div class="hero-stat-v">{start_d.strftime("%b %Y")}–{end_d.strftime("%b %Y")}</div></div>'
        f'<div class="hero-stat-pill gold"><div class="hero-stat-k">Dataset</div><div class="hero-stat-v">Synthetic (Seed 42)</div></div>'
        f'</div>'
        f'</div>'
        f'<div class="hero-accent-line"></div>'
    )

    if filtered.empty:
        st.warning("No bookings match the selected filters. Adjust your sidebar selections to view data.")
        return

    # Core KPIs (zero-division safe)
    total_bookings = len(filtered)
    cancelled_count = int((filtered["booking_status"] == "Cancelled").sum())
    completed_count = int((filtered["booking_status"] == "Completed").sum())
    noshow_count = int((filtered["booking_status"] == "No-Show").sum())
    cancel_rate = (cancelled_count / total_bookings * 100) if total_bookings else 0.0
    total_nights = filtered["total_nights"].sum()
    gross_val = filtered["total_booking_value_inr"].sum()
    commission = filtered["commission_inr"].sum()
    retained_fees = filtered["retained_fee_inr"].sum()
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
            kpi_card("Total Reservations", f"{total_bookings:,}", f"{completed_count:,} completed · {noshow_count:,} no-show", "🛎️")
        with c2:
            kpi_card("Cancellation Rate", f"{cancel_rate:.1f}%", f"{cancelled_count:,} cancelled bookings", "📉", accent="coral", pill_tone="danger")
        with c3:
            kpi_card("Realized Revenue", format_inr(realized_rev), f"ADR ₹{adr:,.0f} · Net ₹{net_adr:,.0f}", "💎", accent="teal", pill_tone="success")
        with c4:
            kpi_card("Cancellation Loss", format_inr(cancel_loss), f"{loss_rate:.1f}% of gross value", "⚠️", accent="gold", pill_tone="gold")

        # Unique Revenue Integrity Meter
        pure_realized = max(0.0, realized_rev - retained_fees)
        denom = max(pure_realized + retained_fees + cancel_loss, 1.0)
        p_real = pure_realized / denom * 100
        p_ret = retained_fees / denom * 100
        p_loss = cancel_loss / denom * 100
        st.html(
            f'<div class="meter-card">'
            f'<div class="meter-header">'
            f'<strong>Revenue Integrity Meter</strong>'
            f'<span>'
            f'<span style="color:{TEAL};font-weight:700;">● Stay Revenue {p_real:.1f}% ({format_inr(pure_realized)})</span> &nbsp;&nbsp; '
            f'<span style="color:{GOLD};font-weight:700;">● Retained Fees {p_ret:.1f}% ({format_inr(retained_fees)})</span> &nbsp;&nbsp; '
            f'<span style="color:{CORAL};font-weight:700;">● Unrecovered Loss {p_loss:.1f}% ({format_inr(cancel_loss)})</span>'
            f'</span>'
            f'</div>'
            f'<div class="meter-track">'
            f'<div class="meter-seg-realized" style="width:{p_real:.2f}%;"></div>'
            f'<div class="meter-seg-retained" style="width:{p_ret:.2f}%;"></div>'
            f'<div class="meter-seg-lost" style="width:{p_loss:.2f}%;"></div>'
            f'</div>'
            f'</div>'
        )

        section_header("01", "Portfolio Momentum & Status Mix")

        col_l, col_r = st.columns((1.5, 1))
        with col_l:
            monthly = (
                filtered.groupby("year_month", as_index=False)
                .agg(bookings=("booking_id", "count"), cancel_rate=("is_cancelled", lambda s: s.mean() * 100), season=("season", "first"))
                .sort_values("year_month")
            )
            fig_trend = go.Figure()
            for _, row in monthly.iterrows():
                if row["season"] == "Peak":
                    fig_trend.add_vrect(
                        x0=row["year_month"], x1=row["year_month"],
                        fillcolor=GOLD_LIGHT, opacity=0.45, layer="below", line_width=14, line_color=GOLD_LIGHT,
                    )
            fig_trend.add_bar(x=monthly["year_month"], y=monthly["bookings"], name="Bookings", marker_color=NAVY_SOFT, opacity=0.92)
            fig_trend.add_scatter(
                x=monthly["year_month"], y=monthly["cancel_rate"], name="Cancel Rate (%)",
                yaxis="y2", mode="lines+markers",
                line=dict(color=CORAL, width=2.8),
                marker=dict(size=6, color=GOLD, line=dict(color=CORAL, width=1.5)),
            )
            fig_trend = style_fig(fig_trend, "Monthly Booking Volume & Cancellation Rate (Gold = Peak Season)", height=390)
            fig_trend.update_layout(
                yaxis=dict(title="Bookings"),
                yaxis2=dict(title="Cancel Rate (%)", overlaying="y", side="right", rangemode="tozero", showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
            )
            st.plotly_chart(fig_trend, width="stretch")

        with col_r:
            status_df = filtered["booking_status"].value_counts().reset_index()
            status_df.columns = ["booking_status", "count"]
            color_map = {"Completed": TEAL, "Cancelled": CORAL, "No-Show": GOLD, "Confirmed": NAVY_SOFT, "Checked-In": "#6366F1"}
            fig_status = px.pie(
                status_df, names="booking_status", values="count", hole=0.62,
                color="booking_status", color_discrete_map=color_map,
            )
            fig_status.update_traces(textposition="outside", textinfo="percent+label")
            fig_status.add_annotation(
                text=f"<b>{total_bookings:,}</b><br><span style='font-size:11px;color:{SLATE}'>reservations</span>",
                x=0.5, y=0.5, showarrow=False, font=dict(size=18, color=NAVY),
            )
            fig_status = style_fig(fig_status, "Reservation Status Breakdown", height=390)
            fig_status.update_layout(showlegend=False)
            st.plotly_chart(fig_status, width="stretch")

        section_header("02", "Channel Risk & Property Positioning Quadrants")

        col_b1, col_b2 = st.columns(2)
        with col_b1:
            ch_df = (
                filtered.groupby("channel_name", as_index=False)
                .agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100), bookings=("booking_id", "count"))
                .sort_values("cancel_rate", ascending=True)
            )
            fig_ch = px.bar(
                ch_df, x="cancel_rate", y="channel_name", orientation="h", text_auto=".1f",
                labels={"cancel_rate": "Cancel Rate (%)", "channel_name": ""},
                color="cancel_rate", color_continuous_scale=[[0, TEAL], [0.5, GOLD], [1, CORAL]],
            )
            fig_ch = style_fig(fig_ch, "Cancellation Rate (%) by Booking Channel", height=350)
            fig_ch.update_layout(coloraxis_showscale=False)
            st.plotly_chart(fig_ch, width="stretch")

        with col_b2:
            prop_df = (
                filtered.groupby(["hotel_name", "hotel_type"], as_index=False)
                .agg(bookings=("booking_id", "count"), adr=("adr_inr", "mean"), cancel_rate=("is_cancelled", lambda s: s.mean() * 100))
            )
            fig_quad = px.scatter(
                prop_df, x="adr", y="cancel_rate", size="bookings", color="hotel_type",
                hover_name="hotel_name", size_max=34,
                color_discrete_sequence=[NAVY_SOFT, GOLD, TEAL, CORAL],
                labels={"adr": "Mean ADR (₹)", "cancel_rate": "Cancel Rate (%)", "hotel_type": "Type"},
            )
            if len(prop_df) > 1:
                fig_quad.add_vline(x=prop_df["adr"].median(), line_dash="dot", line_color="#94A3B8")
                fig_quad.add_hline(y=prop_df["cancel_rate"].median(), line_dash="dot", line_color="#94A3B8")
            fig_quad = style_fig(fig_quad, "Property Quadrant: ADR vs. Cancellation Risk", height=350)
            fig_quad.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1))
            st.plotly_chart(fig_quad, width="stretch")

    # -----------------------------------------------------------------------
    # PAGE 2: Drivers & Economics
    # -----------------------------------------------------------------------
    elif page == "Drivers & Economics":
        section_header("01", "Lead-Time Escalation & Policy Risk Matrix")

        c1, c2 = st.columns(2)
        with c1:
            lt_df = (
                filtered.groupby("lead_time_bucket", as_index=False)
                .agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100), bookings=("booking_id", "count"))
            )
            lt_df["order"] = lt_df["lead_time_bucket"].map({b: i for i, b in enumerate(BUCKET_ORDER)})
            lt_df = lt_df.sort_values("order")
            fig_lt = go.Figure()
            fig_lt.add_bar(x=lt_df["lead_time_bucket"], y=lt_df["cancel_rate"], marker_color=[TEAL, "#5DA89E", GOLD, "#DD7E5C", CORAL][:len(lt_df)], text=lt_df["cancel_rate"].round(1), textposition="outside", name="Cancel %")
            fig_lt.add_scatter(x=lt_df["lead_time_bucket"], y=lt_df["cancel_rate"], mode="lines+markers", line=dict(color=NAVY, width=2, dash="dot"), name="Trend")
            fig_lt = style_fig(fig_lt, "Cancellation Rate (%) by Lead-Time Bucket", height=365)
            fig_lt.update_layout(showlegend=False, yaxis_title="Cancel Rate (%)")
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
            fig_heat = style_fig(fig_heat, "Heatmap: Deposit Policy × Lead-Time Bucket", height=365)
            st.plotly_chart(fig_heat, width="stretch")

        section_header("02", "Commission Erosion & Loyalty Impact")

        c3, c4 = st.columns(2)
        with c3:
            econ = (
                filtered.groupby("channel_name", as_index=False)
                .agg(gross=("total_booking_value_inr", "sum"), comm=("commission_inr", "sum"), nights=("total_nights", "sum"))
            )
            econ["Gross ADR"] = econ["gross"] / econ["nights"].replace(0, pd.NA)
            econ["Net ADR"] = (econ["gross"] - econ["comm"]) / econ["nights"].replace(0, pd.NA)
            econ_melt = econ.melt(id_vars="channel_name", value_vars=["Gross ADR", "Net ADR"], var_name="Metric", value_name="INR")
            fig_adr = px.bar(
                econ_melt, x="channel_name", y="INR", color="Metric", barmode="group",
                color_discrete_map={"Gross ADR": NAVY_SOFT, "Net ADR": GOLD},
                labels={"channel_name": "", "INR": "ADR (₹ / night)"},
            )
            fig_adr = style_fig(fig_adr, "Gross ADR vs. Net ADR (After OTA Commissions)", height=365)
            fig_adr.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1))
            st.plotly_chart(fig_adr, width="stretch")

        with c4:
            loy_order = ["None", "Silver", "Gold", "Platinum"]
            loy_df = (
                filtered.groupby("loyalty_tier", as_index=False)
                .agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100), bookings=("booking_id", "count"))
            )
            loy_df["order"] = loy_df["loyalty_tier"].map({k: i for i, k in enumerate(loy_order)})
            loy_df = loy_df.sort_values("order")
            fig_loy = px.bar(
                loy_df, x="loyalty_tier", y="cancel_rate", text_auto=".1f",
                color="loyalty_tier", color_discrete_sequence=[CORAL, GOLD, NAVY_SOFT, TEAL],
                labels={"loyalty_tier": "Loyalty Tier", "cancel_rate": "Cancel Rate (%)"},
            )
            fig_loy = style_fig(fig_loy, "Cancellation Rate (%) by Guest Loyalty Tier", height=365)
            fig_loy.update_layout(showlegend=False)
            st.plotly_chart(fig_loy, width="stretch")

        section_header("03", "Property Performance Benchmark")

        hotel_df = (
            filtered.groupby("hotel_name", as_index=False)
            .agg(cancel_rate=("is_cancelled", lambda s: s.mean() * 100))
            .sort_values("cancel_rate", ascending=True)
        )
        avg_rate = hotel_df["cancel_rate"].mean()
        fig_htl = px.bar(
            hotel_df, x="cancel_rate", y="hotel_name", orientation="h", text_auto=".1f",
            labels={"cancel_rate": "Cancel Rate (%)", "hotel_name": ""},
            color="cancel_rate", color_continuous_scale=[[0, TEAL], [0.5, GOLD], [1, CORAL]],
        )
        fig_htl.add_vline(x=avg_rate, line_dash="dash", line_color=NAVY, annotation_text=f"Chain Avg {avg_rate:.1f}%", annotation_position="top right")
        fig_htl = style_fig(fig_htl, "All Hotels Ranked by Cancellation Rate (%)", height=430)
        fig_htl.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_htl, width="stretch")

    # -----------------------------------------------------------------------
    # PAGE 3: Insights & Dual-Lever Revenue Recovery Simulator
    # -----------------------------------------------------------------------
    elif page == "Insights & Simulator":
        section_header("01", "Live Diagnostic Insights")

        top_ch = filtered.groupby("channel_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        top_pol = filtered.groupby("policy_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        top_htl = filtered.groupby("hotel_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        avg_lead_cancel = filtered.loc[filtered["is_cancelled"] == 1, "lead_time_days"].mean()
        avg_lead_comp = filtered.loc[filtered["booking_status"] == "Completed", "lead_time_days"].mean()

        r1, r2 = st.columns(2)
        with r1:
            insight_card(
                "01 · Highest-Risk Channel",
                f"{top_ch.index[0]} ({top_ch.iloc[0]:.1f}%)",
                f"Cancels far more frequently than <b>{top_ch.index[-1]}</b> ({top_ch.iloc[-1]:.1f}%). Direct channels reduce both cancellation churn and commission bleed.",
                tone="danger",
            )
            insight_card(
                "03 · Lead-Time Risk Window",
                f"{(avg_lead_cancel if pd.notna(avg_lead_cancel) else 0):.1f} vs. {(avg_lead_comp if pd.notna(avg_lead_comp) else 0):.1f} days",
                "Cancelled reservations were booked noticeably further ahead than completed stays — making 60+ day horizons the top deposit-policy target.",
                tone="gold",
            )
        with r2:
            insight_card(
                "02 · Deposit Policy Spread",
                f"{top_pol.index[0]} ({top_pol.iloc[0]:.1f}%)",
                f"Compared with <b>{top_pol.index[-1]}</b> ({top_pol.iloc[-1]:.1f}%). Tiered partial deposits on long-lead bookings sharply reduce unrecovered loss.",
                tone="danger",
            )
            sat_txt = f"{avg_sat:.2f} / 5.0" if avg_sat is not None else "N/A"
            insight_card(
                "04 · Top Performing Property",
                f"{top_htl.index[-1]} ({top_htl.iloc[-1]:.1f}%)",
                f"Lowest cancellation rate in the current filter slice. Completed-stay guest satisfaction averages <b>{sat_txt}</b>.",
                tone="success",
            )

        section_header("02", "Dual-Lever Revenue Recovery Simulator")

        s1, s2 = st.columns((1.1, 1.1))
        with s1:
            red_pp = st.slider(
                "Cancellation rate reduction (percentage points)",
                min_value=0.0,
                max_value=min(20.0, max(1.0, round(cancel_rate, 1))),
                value=min(5.0, max(1.0, round(cancel_rate, 1))),
                step=0.5,
            )
            ota_shift_pct = st.slider(
                "Shift OTA bookings to Direct Website (%)",
                min_value=0,
                max_value=40,
                value=15,
                step=5,
            )
            st.caption("Combines avoided cancellation loss + saved OTA commissions computed live from your active filter slice.")

        avg_loss_per_cancel = (cancel_loss / cancelled_count) if cancelled_count else 0.0
        saved_bookings = min(cancelled_count, int(round(total_bookings * (red_pp / 100.0))))
        cancel_recovered = saved_bookings * avg_loss_per_cancel
        ota_comm = filtered.loc[filtered["channel_category"] == "OTA", "commission_inr"].sum()
        comm_saved = ota_comm * (ota_shift_pct / 100.0)
        total_upside = cancel_recovered + comm_saved

        with s2:
            st.html(
                f'<div class="sim-card">'
                f'<div class="kpi-label">Total Estimated Revenue Upside</div>'
                f'<div class="sim-big">{format_inr(total_upside)}</div>'
                f'<div class="sim-sub-grid">'
                f'<span><strong>Cancel Recovery:</strong> {format_inr(cancel_recovered)} ({saved_bookings:,} stays)</span>'
                f'<span><strong>Commission Saved:</strong> {format_inr(comm_saved)}</span>'
                f'<span><strong>New Cancel Rate:</strong> {max(0.0, cancel_rate - red_pp):.1f}%</span>'
                f'</div>'
                f'</div>'
            )

        sim_chart_df = pd.DataFrame({
            "Scenario": ["Baseline Realized", "Projected (+ Recovery & Savings)"],
            "Revenue (Cr)": [realized_rev / 1e7, (realized_rev + total_upside) / 1e7],
        })
        fig_sim = px.bar(
            sim_chart_df, x="Scenario", y="Revenue (Cr)", text_auto=".2f",
            color="Scenario", color_discrete_sequence=[NAVY_SOFT, TEAL],
            labels={"Revenue (Cr)": "Revenue (₹ Crore)"},
        )
        fig_sim = style_fig(fig_sim, "Baseline vs. Simulated Realized Revenue (₹ Crore)", height=290)
        fig_sim.update_layout(showlegend=False)
        st.plotly_chart(fig_sim, width="stretch")

    # -----------------------------------------------------------------------
    # PAGE 4: Data Explorer
    # -----------------------------------------------------------------------
    else:
        section_header("01", "Granular Reservation Explorer")

        f1, f2 = st.columns((1.4, 1))
        with f1:
            search_q = st.text_input("Search Booking ID, Hotel, or Channel", placeholder="e.g., BK000120, Backwater, Booking.com")
        with f2:
            status_choice = st.selectbox("Quick Status Filter", ["All"] + sorted(filtered["booking_status"].unique()))

        explorer_df = filtered.copy()
        if status_choice != "All":
            explorer_df = explorer_df[explorer_df["booking_status"] == status_choice]
        if search_q.strip():
            q = search_q.strip().lower()
            explorer_df = explorer_df[
                explorer_df["booking_id"].str.lower().str.contains(q, na=False)
                | explorer_df["hotel_name"].str.lower().str.contains(q, na=False)
                | explorer_df["channel_name"].str.lower().str.contains(q, na=False)
            ]

        m1, m2, m3 = st.columns(3)
        with m1:
            kpi_card("Matching Rows", f"{len(explorer_df):,}", "Filtered table scope", "📋")
        with m2:
            kpi_card("Avg ADR", f"₹{(explorer_df['adr_inr'].mean() if len(explorer_df) else 0):,.0f}", "Across matching rows", "🏷️", accent="gold", pill_tone="gold")
        with m3:
            kpi_card("Cancel Share", f"{(explorer_df['is_cancelled'].mean() * 100 if len(explorer_df) else 0):.1f}%", "Within matching rows", "📊", accent="coral", pill_tone="danger")

        display_cols = [
            "booking_id", "checkin_date", "hotel_name", "city", "hotel_type",
            "room_type_name", "channel_name", "policy_name", "loyalty_tier",
            "lead_time_days", "total_nights", "adr_inr", "realized_revenue_inr",
            "cancellation_loss_inr", "booking_status", "guest_satisfaction_score",
        ]
        st.dataframe(
            explorer_df[display_cols].head(500),
            width="stretch",
            height=440,
            column_config={
                "adr_inr": st.column_config.NumberColumn("ADR (₹)", format="₹%.0f"),
                "realized_revenue_inr": st.column_config.NumberColumn("Realized (₹)", format="₹%.0f"),
                "cancellation_loss_inr": st.column_config.NumberColumn("Cancel Loss (₹)", format="₹%.0f"),
                "guest_satisfaction_score": st.column_config.ProgressColumn("Satisfaction", min_value=1.0, max_value=5.0, format="%.1f / 5"),
            },
        )
        st.caption(f"Showing first {min(500, len(explorer_df)):,} of {len(explorer_df):,} matching bookings. Download exports all matching rows.")
        st.download_button(
            label="⬇️ Download Matching Bookings (CSV)",
            data=explorer_df[display_cols].to_csv(index=False).encode("utf-8"),
            file_name="meridian_grand_filtered_bookings.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
