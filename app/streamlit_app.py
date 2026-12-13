"""Hotel Booking and Cancellation Analysis — Interactive BI Dashboard.

Clean, minimal analytics interface built with Streamlit and Plotly.
Reads cleaned CSVs from data/clean/ using relative paths.
Uses st.html() for custom markup so HTML/CSS never renders as Markdown.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Hotel Booking Analysis",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Restrained BI palette
TEXT = "#111827"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
BLUE = "#2B4C7E"
BLUE_LIGHT = "#93B1D8"
TEAL = "#0F766E"
RED = "#C83E4D"
AMBER = "#B45309"
GRAY_BAR = "#CBD5E1"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"

SEASON_MAP = {
    1: "Peak", 2: "Shoulder", 3: "Shoulder", 4: "Shoulder",
    5: "Peak", 6: "Peak", 7: "Monsoon", 8: "Monsoon",
    9: "Monsoon", 10: "Shoulder", 11: "Peak", 12: "Peak",
}
BUCKET_ORDER = ["0-7 days", "8-30 days", "31-60 days", "61-120 days", "121+ days"]


def inject_css() -> None:
    st.html(
        f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, .stApp {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: {TEXT};
}}
.stApp {{ background-color: #F5F6F8; }}
.block-container {{
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1380px;
}}
footer {{ visibility: hidden; }}
section[data-testid="stSidebar"] {{
    background-color: #FFFFFF;
    border-right: 1px solid {BORDER};
}}
.page-title {{
    font-size: 1.45rem;
    font-weight: 700;
    color: {TEXT};
    letter-spacing: -0.02em;
    margin: 0;
}}
.page-sub {{
    font-size: 0.85rem;
    color: {MUTED};
    margin: 0.2rem 0 1.1rem 0;
}}
.metric-box {{
    background: #FFFFFF;
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 0.95rem 1.1rem;
    height: 100%;
}}
.metric-label {{
    font-size: 0.78rem;
    font-weight: 500;
    color: {MUTED};
    margin-bottom: 0.35rem;
}}
.metric-val {{
    font-size: 1.55rem;
    font-weight: 700;
    color: {TEXT};
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
}}
.metric-sub {{
    font-size: 0.76rem;
    color: {MUTED};
    margin-top: 0.3rem;
}}
.metric-sub.bad {{ color: {RED}; }}
.metric-sub.good {{ color: {TEAL}; }}
.sec-label {{
    font-size: 0.95rem;
    font-weight: 600;
    color: {TEXT};
    margin: 1.25rem 0 0.55rem 0;
}}
.note-box {{
    background: #FFFFFF;
    border: 1px solid {BORDER};
    border-left: 3px solid {BLUE};
    border-radius: 6px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.65rem;
    font-size: 0.86rem;
    color: #374151;
    line-height: 1.5;
}}
.note-box strong {{ color: {TEXT}; }}
.split-bar-wrap {{
    background: #FFFFFF;
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 0.8rem 1.1rem;
    margin-top: 0.75rem;
}}
.split-legend {{
    display: flex;
    justify-content: space-between;
    font-size: 0.78rem;
    color: #374151;
    margin-bottom: 0.45rem;
    flex-wrap: wrap;
    gap: 0.5rem;
}}
.split-track {{
    display: flex;
    height: 8px;
    border-radius: 4px;
    overflow: hidden;
    background: #E5E7EB;
}}
div[data-testid="stPlotlyChart"] {{
    background: #FFFFFF;
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 0.35rem 0.45rem 0.15rem 0.45rem;
}}
.sidebar-meta {{
    font-size: 0.76rem;
    color: {MUTED};
    background: #F9FAFB;
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 0.6rem 0.75rem;
    margin-top: 0.75rem;
    line-height: 1.5;
}}
</style>"""
    )


def metric_box(label: str, value: str, sub: str, tone: str = "") -> None:
    st.html(
        f'<div class="metric-box">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="metric-val">{value}</div>'
        f'<div class="metric-sub {tone}">{sub}</div>'
        f'</div>'
    )


def style_fig(fig: go.Figure, title: str, height: int = 340) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(family="Inter, sans-serif", size=13, color=TEXT), x=0.015, y=0.96),
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, sans-serif", color="#374151", size=11.5),
        margin=dict(l=16, r=16, t=48, b=18),
        hoverlabel=dict(bgcolor=TEXT, font_color="#FFFFFF", font_size=12),
    )
    fig.update_xaxes(showgrid=False, linecolor=BORDER, tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor="#F3F4F6", zeroline=False, tickfont=dict(color=MUTED))
    return fig


def format_inr(val: float) -> str:
    if abs(val) >= 1e7:
        return f"₹{val / 1e7:,.2f} Cr"
    if abs(val) >= 1e5:
        return f"₹{val / 1e5:,.2f} L"
    return f"₹{val:,.0f}"


@st.cache_data
def load_data() -> pd.DataFrame:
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
        labels=BUCKET_ORDER,
    ).astype(str)
    return df


def main() -> None:
    inject_css()
    df = load_data()

    # Sidebar
    with st.sidebar:
        st.markdown("**Hotel Booking Analysis**")
        page = st.radio(
            "View",
            ["Overview", "Drivers", "Recovery model", "Records"],
            label_visibility="collapsed",
        )
        st.divider()
        st.caption("Filters")

        min_d, max_d = df["checkin_dt"].min().date(), df["checkin_dt"].max().date()
        date_range = st.date_input("Check-in dates", value=(min_d, max_d), min_value=min_d, max_value=max_d)

        cities = sorted(df["city"].dropna().unique())
        sel_cities = st.multiselect("City", cities, default=cities)

        htypes = sorted(df["hotel_type"].dropna().unique())
        sel_htypes = st.multiselect("Property type", htypes, default=htypes)

        chans = sorted(df["channel_name"].dropna().unique())
        sel_chans = st.multiselect("Channel", chans, default=chans)

        pols = sorted(df["policy_name"].dropna().unique())
        sel_pols = st.multiselect("Deposit policy", pols, default=pols)

        loys = sorted(df["loyalty_tier"].dropna().unique())
        sel_loys = st.multiselect("Loyalty tier", loys, default=loys)

    start_d, end_d = date_range if isinstance(date_range, (tuple, list)) and len(date_range) == 2 else (min_d, max_d)

    filtered = df[
        (df["checkin_dt"].dt.date >= start_d)
        & (df["checkin_dt"].dt.date <= end_d)
        & (df["city"].isin(sel_cities))
        & (df["hotel_type"].isin(sel_htypes))
        & (df["channel_name"].isin(sel_chans))
        & (df["policy_name"].isin(sel_pols))
        & (df["loyalty_tier"].isin(sel_loys))
    ].copy()

    pct_shown = (len(filtered) / len(df) * 100) if len(df) else 0.0
    with st.sidebar:
        st.html(
            f'<div class="sidebar-meta">'
            f'Showing {len(filtered):,} of {len(df):,} bookings ({pct_shown:.1f}%)<br>'
            f'Source: synthetic CSVs (seed 42)'
            f'</div>'
        )

    # Header
    st.html(
        f'<h1 class="page-title">Hotel Booking &amp; Cancellation Analysis</h1>'
        f'<p class="page-sub">Meridian Grand Hospitality Group &middot; {filtered["hotel_id"].nunique() if not filtered.empty else 0} properties &middot; '
        f'{start_d.strftime("%b %Y")} – {end_d.strftime("%b %Y")} (synthetic dataset)</p>'
    )

    if filtered.empty:
        st.warning("No bookings match the selected filters.")
        return

    # KPIs
    n_total = len(filtered)
    n_cancel = int((filtered["booking_status"] == "Cancelled").sum())
    n_comp = int((filtered["booking_status"] == "Completed").sum())
    n_noshow = int((filtered["booking_status"] == "No-Show").sum())
    cancel_rate = (n_cancel / n_total * 100) if n_total else 0.0
    nights = filtered["total_nights"].sum()
    gross_val = filtered["total_booking_value_inr"].sum()
    commission = filtered["commission_inr"].sum()
    retained = filtered["retained_fee_inr"].sum()
    adr = (gross_val / nights) if nights else 0.0
    net_adr = ((gross_val - commission) / nights) if nights else 0.0
    realized = filtered["realized_revenue_inr"].sum()
    loss = filtered["cancellation_loss_inr"].sum()
    loss_pct = (loss / gross_val * 100) if gross_val else 0.0
    sat_s = filtered.loc[filtered["booking_status"] == "Completed", "guest_satisfaction_score"].dropna()
    avg_sat = sat_s.mean() if not sat_s.empty else None

    # ------------------------------------------------------------------
    # Overview
    # ------------------------------------------------------------------
    if page == "Overview":
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            metric_box("Bookings", f"{n_total:,}", f"{n_comp:,} completed · {n_noshow:,} no-show")
        with c2:
            metric_box("Cancellation rate", f"{cancel_rate:.1f}%", f"{n_cancel:,} cancelled", tone="bad")
        with c3:
            metric_box("Realized revenue", format_inr(realized), f"ADR ₹{adr:,.0f} · Net ₹{net_adr:,.0f}", tone="good")
        with c4:
            metric_box("Cancellation loss", format_inr(loss), f"{loss_pct:.1f}% of gross booking value", tone="bad")

        stay_rev = max(0.0, realized - retained)
        total_bar = max(stay_rev + retained + loss, 1.0)
        p_stay = stay_rev / total_bar * 100
        p_ret = retained / total_bar * 100
        p_loss = loss / total_bar * 100
        st.html(
            f'<div class="split-bar-wrap">'
            f'<div class="split-legend">'
            f'<span><strong>Booking value breakdown</strong></span>'
            f'<span>'
            f'<span style="color:{TEAL};">■</span> Completed stays {p_stay:.1f}% ({format_inr(stay_rev)}) &nbsp;&nbsp; '
            f'<span style="color:{AMBER};">■</span> Retained fees {p_ret:.1f}% ({format_inr(retained)}) &nbsp;&nbsp; '
            f'<span style="color:{RED};">■</span> Lost to cancellation {p_loss:.1f}% ({format_inr(loss)})'
            f'</span>'
            f'</div>'
            f'<div class="split-track">'
            f'<div style="width:{p_stay:.2f}%;background:{TEAL};"></div>'
            f'<div style="width:{p_ret:.2f}%;background:{AMBER};"></div>'
            f'<div style="width:{p_loss:.2f}%;background:{RED};"></div>'
            f'</div>'
            f'</div>'
        )

        st.html('<div class="sec-label">Monthly trend &amp; status split</div>')
        col_l, col_r = st.columns((1.55, 1))
        with col_l:
            monthly = (
                filtered.groupby("year_month", as_index=False)
                .agg(bookings=("booking_id", "count"), cancel_rate=("is_cancelled", lambda s: s.mean() * 100))
                .sort_values("year_month")
            )
            fig = go.Figure()
            fig.add_bar(x=monthly["year_month"], y=monthly["bookings"], name="Bookings", marker_color=BLUE_LIGHT)
            fig.add_scatter(x=monthly["year_month"], y=monthly["cancel_rate"], name="Cancel rate (%)", yaxis="y2", mode="lines+markers", line=dict(color=RED, width=2), marker=dict(size=5))
            fig = style_fig(fig, "Bookings and cancellation rate by check-in month", height=350)
            fig.update_layout(
                yaxis=dict(title="Bookings"),
                yaxis2=dict(title="Cancel rate (%)", overlaying="y", side="right", rangemode="tozero", showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
            )
            st.plotly_chart(fig, width="stretch")

        with col_r:
            st_df = filtered["booking_status"].value_counts().reset_index()
            st_df.columns = ["status", "count"]
            cmap = {"Completed": BLUE, "Cancelled": RED, "No-Show": AMBER, "Confirmed": GRAY_BAR, "Checked-In": TEAL}
            fig_p = px.pie(st_df, names="status", values="count", hole=0.58, color="status", color_discrete_map=cmap)
            fig_p.update_traces(textposition="outside", textinfo="percent+label")
            fig_p = style_fig(fig_p, "Reservation status", height=350)
            fig_p.update_layout(showlegend=False)
            st.plotly_chart(fig_p, width="stretch")

        st.html('<div class="sec-label">Channel &amp; property comparison</div>')
        col_b1, col_b2 = st.columns(2)
        with col_b1:
            ch = filtered.groupby("channel_name", as_index=False).agg(rate=("is_cancelled", lambda s: s.mean() * 100)).sort_values("rate")
            fig_ch = px.bar(ch, x="rate", y="channel_name", orientation="h", text_auto=".1f", labels={"rate": "Cancel rate (%)", "channel_name": ""})
            fig_ch.update_traces(marker_color=[RED if r >= cancel_rate else BLUE for r in ch["rate"]])
            fig_ch = style_fig(fig_ch, "Cancellation rate by channel", height=320)
            st.plotly_chart(fig_ch, width="stretch")

        with col_b2:
            prop = filtered.groupby(["hotel_name", "hotel_type"], as_index=False).agg(bookings=("booking_id", "count"), adr=("adr_inr", "mean"), rate=("is_cancelled", lambda s: s.mean() * 100))
            fig_q = px.scatter(prop, x="adr", y="rate", size="bookings", color="hotel_type", hover_name="hotel_name", color_discrete_sequence=[BLUE, TEAL, AMBER, RED], labels={"adr": "Mean ADR (₹)", "rate": "Cancel rate (%)", "hotel_type": "Type"}, size_max=28)
            if len(prop) > 1:
                fig_q.add_vline(x=prop["adr"].median(), line_dash="dot", line_color="#9CA3AF")
                fig_q.add_hline(y=prop["rate"].median(), line_dash="dot", line_color="#9CA3AF")
            fig_q = style_fig(fig_q, "ADR vs cancellation rate by property", height=320)
            fig_q.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1))
            st.plotly_chart(fig_q, width="stretch")

    # ------------------------------------------------------------------
    # Drivers
    # ------------------------------------------------------------------
    elif page == "Drivers":
        st.html('<div class="sec-label">Lead time &amp; deposit policy</div>')
        c1, c2 = st.columns(2)
        with c1:
            lt = filtered.groupby("lead_time_bucket", as_index=False).agg(rate=("is_cancelled", lambda s: s.mean() * 100))
            lt["ord"] = lt["lead_time_bucket"].map({b: i for i, b in enumerate(BUCKET_ORDER)})
            lt = lt.sort_values("ord")
            fig_lt = px.bar(lt, x="lead_time_bucket", y="rate", text_auto=".1f", labels={"lead_time_bucket": "Lead time", "rate": "Cancel rate (%)"})
            fig_lt.update_traces(marker_color=BLUE)
            fig_lt = style_fig(fig_lt, "Cancellation rate by lead time", height=340)
            st.plotly_chart(fig_lt, width="stretch")

        with c2:
            heat = filtered.pivot_table(index="policy_name", columns="lead_time_bucket", values="is_cancelled", aggfunc="mean") * 100
            heat = heat[[b for b in BUCKET_ORDER if b in heat.columns]]
            fig_h = px.imshow(heat, text_auto=".1f", aspect="auto", color_continuous_scale=[[0, "#F3F4F6"], [0.5, "#FDE68A"], [1, RED]], labels={"color": "Cancel %"})
            fig_h = style_fig(fig_h, "Policy × lead time cancellation rate (%)", height=340)
            st.plotly_chart(fig_h, width="stretch")

        st.html('<div class="sec-label">Channel commission impact &amp; loyalty</div>')
        c3, c4 = st.columns(2)
        with c3:
            econ = filtered.groupby("channel_name", as_index=False).agg(gross=("total_booking_value_inr", "sum"), comm=("commission_inr", "sum"), nights=("total_nights", "sum"))
            econ["Gross ADR"] = econ["gross"] / econ["nights"].replace(0, pd.NA)
            econ["Net ADR"] = (econ["gross"] - econ["comm"]) / econ["nights"].replace(0, pd.NA)
            em = econ.melt(id_vars="channel_name", value_vars=["Gross ADR", "Net ADR"], var_name="Type", value_name="INR")
            fig_a = px.bar(em, x="channel_name", y="INR", color="Type", barmode="group", color_discrete_map={"Gross ADR": GRAY_BAR, "Net ADR": BLUE}, labels={"channel_name": "", "INR": "₹ / night"})
            fig_a = style_fig(fig_a, "Gross vs net ADR after commission", height=340)
            fig_a.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1))
            st.plotly_chart(fig_a, width="stretch")

        with c4:
            lo = ["None", "Silver", "Gold", "Platinum"]
            ld = filtered.groupby("loyalty_tier", as_index=False).agg(rate=("is_cancelled", lambda s: s.mean() * 100))
            ld["ord"] = ld["loyalty_tier"].map({k: i for i, k in enumerate(lo)})
            ld = ld.sort_values("ord")
            fig_l = px.bar(ld, x="loyalty_tier", y="rate", text_auto=".1f", labels={"loyalty_tier": "Loyalty tier", "rate": "Cancel rate (%)"})
            fig_l.update_traces(marker_color=TEAL)
            fig_l = style_fig(fig_l, "Cancellation rate by loyalty tier", height=340)
            st.plotly_chart(fig_l, width="stretch")

        htl = filtered.groupby("hotel_name", as_index=False).agg(rate=("is_cancelled", lambda s: s.mean() * 100)).sort_values("rate")
        fig_htl = px.bar(htl, x="rate", y="hotel_name", orientation="h", text_auto=".1f", labels={"rate": "Cancel rate (%)", "hotel_name": ""})
        fig_htl.update_traces(marker_color=[RED if r >= htl["rate"].mean() else BLUE for r in htl["rate"]])
        fig_htl.add_vline(x=htl["rate"].mean(), line_dash="dash", line_color=MUTED, annotation_text=f"Avg {htl['rate'].mean():.1f}%", annotation_position="top right")
        fig_htl = style_fig(fig_htl, "Cancellation rate by property", height=400)
        st.plotly_chart(fig_htl, width="stretch")

    # ------------------------------------------------------------------
    # Recovery model & takeaways
    # ------------------------------------------------------------------
    elif page == "Recovery model":
        top_ch = filtered.groupby("channel_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        top_pol = filtered.groupby("policy_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        top_htl = filtered.groupby("hotel_name")["is_cancelled"].mean().mul(100).sort_values(ascending=False)
        lc = filtered.loc[filtered["is_cancelled"] == 1, "lead_time_days"].mean()
        ls = filtered.loc[filtered["booking_status"] == "Completed", "lead_time_days"].mean()

        st.html('<div class="sec-label">Key findings (current filter)</div>')
        st.html(
            f'<div class="note-box"><strong>Channel gap:</strong> {top_ch.index[0]} has the highest cancellation rate ({top_ch.iloc[0]:.1f}%), compared with {top_ch.index[-1]} ({top_ch.iloc[-1]:.1f}%).</div>'
            f'<div class="note-box"><strong>Policy gap:</strong> {top_pol.index[0]} cancels at {top_pol.iloc[0]:.1f}%, vs {top_pol.index[-1]} at {top_pol.iloc[-1]:.1f}%.</div>'
            f'<div class="note-box"><strong>Lead time:</strong> Cancelled bookings averaged {(lc if pd.notna(lc) else 0):.1f} days of lead time vs {(ls if pd.notna(ls) else 0):.1f} days for completed stays.</div>'
            f'<div class="note-box"><strong>Properties &amp; satisfaction:</strong> {top_htl.index[-1]} has the lowest cancellation rate ({top_htl.iloc[-1]:.1f}%). Average completed-stay satisfaction is {(f"{avg_sat:.2f} / 5" if avg_sat is not None else "N/A")}.</div>'
        )

        st.html('<div class="sec-label">Simple recovery estimate</div>')
        s1, s2 = st.columns((1, 1.15))
        with s1:
            red_pp = st.slider("Reduction in cancellation rate (pp)", 0.0, min(20.0, max(1.0, round(cancel_rate, 1))), min(5.0, max(1.0, round(cancel_rate, 1))), 0.5)
            ota_shift = st.slider("OTA bookings shifted to direct (%)", 0, 40, 15, 5)
            st.caption("Rough estimate based on average cancellation loss and OTA commission rate in the filtered slice.")

        avg_loss = (loss / n_cancel) if n_cancel else 0.0
        saved = min(n_cancel, int(round(n_total * (red_pp / 100.0))))
        rec_cancel = saved * avg_loss
        rec_comm = filtered.loc[filtered["channel_category"] == "OTA", "commission_inr"].sum() * (ota_shift / 100.0)
        upside = rec_cancel + rec_comm

        with s2:
            mc1, mc2 = st.columns(2)
            with mc1:
                metric_box("Est. total upside", format_inr(upside), f"New rate: {max(0.0, cancel_rate - red_pp):.1f}%", tone="good")
            with mc2:
                metric_box("Stays saved", f"{saved:,}", f"Comm. saved: {format_inr(rec_comm)}")

        sdf = pd.DataFrame({"Scenario": ["Current", "Estimated"], "Revenue (Cr)": [realized / 1e7, (realized + upside) / 1e7]})
        fig_s = px.bar(sdf, x="Scenario", y="Revenue (Cr)", text_auto=".2f", color="Scenario", color_discrete_map={"Current": GRAY_BAR, "Estimated": TEAL}, labels={"Revenue (Cr)": "₹ Crore"})
        fig_s = style_fig(fig_s, "Realized revenue: current vs estimated", height=270)
        fig_s.update_layout(showlegend=False)
        st.plotly_chart(fig_s, width="stretch")

    # ------------------------------------------------------------------
    # Records
    # ------------------------------------------------------------------
    else:
        st.html('<div class="sec-label">Booking records</div>')
        f1, f2 = st.columns((1.6, 1))
        with f1:
            q = st.text_input("Search booking ID, hotel, or channel", placeholder="BK000120, Backwater, Booking.com")
        with f2:
            st_pick = st.selectbox("Status", ["All"] + sorted(filtered["booking_status"].unique()))

        edf = filtered.copy()
        if st_pick != "All":
            edf = edf[edf["booking_status"] == st_pick]
        if q.strip():
            ql = q.strip().lower()
            edf = edf[
                edf["booking_id"].str.lower().str.contains(ql, na=False)
                | edf["hotel_name"].str.lower().str.contains(ql, na=False)
                | edf["channel_name"].str.lower().str.contains(ql, na=False)
            ]

        cols = [
            "booking_id", "checkin_date", "hotel_name", "city", "hotel_type",
            "room_type_name", "channel_name", "policy_name", "loyalty_tier",
            "lead_time_days", "total_nights", "adr_inr", "realized_revenue_inr",
            "cancellation_loss_inr", "booking_status", "guest_satisfaction_score",
        ]
        st.dataframe(
            edf[cols].head(500),
            width="stretch",
            height=450,
            column_config={
                "adr_inr": st.column_config.NumberColumn("ADR", format="₹%.0f"),
                "realized_revenue_inr": st.column_config.NumberColumn("Realized", format="₹%.0f"),
                "cancellation_loss_inr": st.column_config.NumberColumn("Loss", format="₹%.0f"),
                "guest_satisfaction_score": st.column_config.NumberColumn("Rating", format="%.1f"),
            },
        )
        st.caption(f"Showing {min(500, len(edf)):,} of {len(edf):,} matching rows.")
        st.download_button(
            "Download CSV",
            data=edf[cols].to_csv(index=False).encode("utf-8"),
            file_name="filtered_hotel_bookings.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
