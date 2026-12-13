"""Python Exploratory Analysis, KPI Calculation & Visualizations.

Reads cleaned CSVs from data/clean/, computes 12 documented KPIs with
zero-division guards, saves reports/kpis.json, generates 7 publication-ready
charts in reports/charts/, and runs an optional stretch baseline cancellation
classifier (scikit-learn) with precision/recall/F1 and feature importance.

NOTE: All findings describe synthetic data relationships generated with SEED=42
and must not be used to make decisions about real individuals.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"

SEASON_MAP = {
    1: "Peak", 2: "Shoulder", 3: "Shoulder", 4: "Shoulder",
    5: "Peak", 6: "Peak", 7: "Monsoon/Off-Peak", 8: "Monsoon/Off-Peak",
    9: "Monsoon/Off-Peak", 10: "Shoulder", 11: "Peak", 12: "Peak",
}

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams.update({"figure.dpi": 140, "axes.titlesize": 12, "axes.labelsize": 10})


def safe_div(num: float, den: float, scale: float = 1.0) -> float:
    """Zero-division safe ratio helper."""
    return round(float(num / den * scale), 2) if den and den != 0 else 0.0


def load_merged() -> pd.DataFrame:
    """Load cleaned tables and merge into a single analytical DataFrame."""
    bookings = pd.read_csv(CLEAN_DIR / "bookings.csv")
    hotels = pd.read_csv(CLEAN_DIR / "hotels.csv")
    guests = pd.read_csv(CLEAN_DIR / "guests.csv", keep_default_na=False)
    rooms = pd.read_csv(CLEAN_DIR / "room_types.csv")
    channels = pd.read_csv(CLEAN_DIR / "booking_channels.csv")
    policies = pd.read_csv(CLEAN_DIR / "deposit_policies.csv")

    df = (
        bookings
        .merge(hotels, on="hotel_id", how="left")
        .merge(guests[["guest_id", "loyalty_tier", "guest_segment", "country", "city_tier", "previous_cancellations", "previous_completed_stays"]], on="guest_id", how="left")
        .merge(rooms[["room_type_id", "room_type_name", "base_rate_inr", "room_tier"]], on="room_type_id", how="left")
        .merge(channels[["channel_id", "channel_name", "channel_category", "commission_rate", "booking_team"]], on="channel_id", how="left")
        .merge(policies[["policy_id", "policy_name", "is_refundable", "cancellation_window_hrs", "deposit_pct"]], on="policy_id", how="left")
    )

    df["checkin_dt"] = pd.to_datetime(df["checkin_date"])
    df["year_month"] = df["checkin_dt"].dt.to_period("M").astype(str)
    df["checkin_month"] = df["checkin_dt"].dt.month
    df["season"] = df["checkin_month"].map(SEASON_MAP)
    df["lead_time_bucket"] = pd.cut(
        df["lead_time_days"],
        bins=[-1, 7, 30, 60, 120, 9999],
        labels=["0-7 Days", "8-30 Days", "31-60 Days", "61-120 Days", "121+ Days"],
    )
    return df


def compute_kpis(df: pd.DataFrame) -> dict:
    """Compute documented hospitality KPIs with explicit definitions."""
    total_bookings = int(len(df))
    cancelled_count = int((df["booking_status"] == "Cancelled").sum())
    noshow_count = int((df["booking_status"] == "No-Show").sum())
    completed_count = int((df["booking_status"] == "Completed").sum())
    active_count = int(df["booking_status"].isin(["Confirmed", "Checked-In"]).sum())

    total_nights = float(df["total_nights"].sum())
    gross_value = float(df["total_booking_value_inr"].sum())
    total_commission = float(df["commission_inr"].sum())
    realized_revenue = float(df["realized_revenue_inr"].sum())
    cancellation_loss = float(df["cancellation_loss_inr"].sum())
    retained_fees = float(df["retained_fee_inr"].sum())

    monthly = df.groupby("year_month").size().sort_index()
    latest_mo = str(monthly.index[-1]) if len(monthly) >= 1 else ""
    prev_mo = str(monthly.index[-2]) if len(monthly) >= 2 else ""
    mom_change_pct = safe_div(monthly.iloc[-1] - monthly.iloc[-2], monthly.iloc[-2], 100.0) if len(monthly) >= 2 else 0.0

    top_channel = df["channel_name"].value_counts().index[0]
    top_channel_share = safe_div(df["channel_name"].value_counts().iloc[0], total_bookings, 100.0)

    top_hotel_type = df["hotel_type"].value_counts().index[0]
    top_hotel_type_share = safe_div(df["hotel_type"].value_counts().iloc[0], total_bookings, 100.0)

    sat_series = df.loc[df["booking_status"] == "Completed", "guest_satisfaction_score"].dropna()

    # Segment snapshots for narrative grounding
    channel_rates = (df.groupby("channel_name")["is_cancelled"].mean() * 100).round(2).sort_values(ascending=False).to_dict()
    policy_rates = (df.groupby("policy_name")["is_cancelled"].mean() * 100).round(2).sort_values(ascending=False).to_dict()
    lead_rates = (df.groupby("lead_time_bucket", observed=True)["is_cancelled"].mean() * 100).round(2).to_dict()
    hotel_summary = (
        df.groupby("hotel_name")
        .agg(
            bookings=("booking_id", "count"),
            cancellation_rate_pct=("is_cancelled", lambda s: round(s.mean() * 100, 2)),
            realized_revenue_inr=("realized_revenue_inr", "sum"),
            cancellation_loss_inr=("cancellation_loss_inr", "sum"),
        )
        .sort_values("cancellation_rate_pct", ascending=False)
    )

    kpis = {
        "data_source": "Synthetic (Meridian Grand Hospitality Group, SEED=42)",
        "date_range": f"{df['checkin_date'].min()} to {df['checkin_date'].max()}",
        "total_bookings": total_bookings,
        "cancelled_bookings": cancelled_count,
        "no_show_bookings": noshow_count,
        "completed_bookings": completed_count,
        "active_bookings": active_count,
        "cancellation_rate_pct": safe_div(cancelled_count, total_bookings, 100.0),
        "no_show_rate_pct": safe_div(noshow_count, total_bookings, 100.0),
        "completion_rate_pct": safe_div(completed_count, total_bookings, 100.0),
        "gross_booking_value_inr": round(gross_value, 2),
        "realized_revenue_inr": round(realized_revenue, 2),
        "cancellation_loss_inr": round(cancellation_loss, 2),
        "retained_fee_inr": round(retained_fees, 2),
        "total_commission_inr": round(total_commission, 2),
        "revenue_loss_rate_pct": safe_div(cancellation_loss, gross_value, 100.0),
        "adr_inr": safe_div(gross_value, total_nights),
        "net_adr_inr": safe_div(gross_value - total_commission, total_nights),
        "avg_adr_per_booking_inr": round(float(df["adr_inr"].mean()), 2),
        "median_adr_per_booking_inr": round(float(df["adr_inr"].median()), 2),
        "avg_lead_time_days": round(float(df["lead_time_days"].mean()), 1),
        "median_lead_time_days": round(float(df["lead_time_days"].median()), 1),
        "avg_length_of_stay_nights": safe_div(total_nights, total_bookings),
        "repeat_guest_share_pct": safe_div(df["is_repeat_guest"].sum(), total_bookings, 100.0),
        "avg_guest_satisfaction": round(float(sat_series.mean()), 2) if len(sat_series) else None,
        "top_channel": top_channel,
        "top_channel_share_pct": top_channel_share,
        "top_hotel_type": top_hotel_type,
        "top_hotel_type_share_pct": top_hotel_type_share,
        "latest_month": latest_mo,
        "prev_month": prev_mo,
        "mom_booking_change_pct": mom_change_pct,
        "cancellation_rate_by_channel_pct": channel_rates,
        "cancellation_rate_by_policy_pct": policy_rates,
        "cancellation_rate_by_lead_bucket_pct": {str(k): float(v) for k, v in lead_rates.items()},
        "highest_cancel_hotel": str(hotel_summary.index[0]),
        "highest_cancel_hotel_rate_pct": float(hotel_summary.iloc[0]["cancellation_rate_pct"]),
        "lowest_cancel_hotel": str(hotel_summary.index[-1]),
        "lowest_cancel_hotel_rate_pct": float(hotel_summary.iloc[-1]["cancellation_rate_pct"]),
    }
    return kpis


def generate_charts(df: pd.DataFrame) -> None:
    """Create 7 readable, labeled PNG charts in reports/charts/."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    # Chart 1: Monthly Booking Volume & Cancellation Rate Trend
    monthly = (
        df.groupby("year_month")
        .agg(bookings=("booking_id", "count"), cancel_rate=("is_cancelled", lambda s: s.mean() * 100))
        .reset_index()
        .sort_values("year_month")
    )
    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.bar(monthly["year_month"], monthly["bookings"], color="#4C78A8", alpha=0.82, label="Total Bookings")
    ax1.set_xlabel("Check-In Month")
    ax1.set_ylabel("Total Bookings", color="#2B4C7E")
    ax1.tick_params(axis="x", rotation=45)
    ax2 = ax1.twinx()
    ax2.plot(monthly["year_month"], monthly["cancel_rate"], color="#E45756", marker="o", linewidth=2.2, label="Cancellation Rate (%)")
    ax2.set_ylabel("Cancellation Rate (%)", color="#B22222")
    ax2.set_ylim(0, max(50, monthly["cancel_rate"].max() + 10))
    plt.title("Monthly Hotel Booking Volume & Cancellation Rate Trend (2024–2025)")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "01_monthly_booking_cancellation_trend.png")
    plt.close(fig)

    # Chart 2: Booking Distribution by Hotel Type & Status
    ct = pd.crosstab(df["hotel_type"], df["booking_status"])
    fig, ax = plt.subplots(figsize=(9, 5))
    ct.plot(kind="bar", stacked=True, ax=ax, colormap="Set2")
    ax.set_title("Reservation Distribution by Hotel Type and Status")
    ax.set_xlabel("Hotel Type")
    ax.set_ylabel("Number of Bookings")
    ax.tick_params(axis="x", rotation=0)
    ax.legend(title="Booking Status", bbox_to_anchor=(1.02, 1), loc="upper left")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "02_bookings_by_hotel_type_status.png")
    plt.close(fig)

    # Chart 3: Cancellation Rate by Deposit Policy & Booking Channel
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    pol_df = df.groupby("policy_name")["is_cancelled"].mean().mul(100).sort_values()
    pol_df.plot(kind="barh", ax=axes[0], color="#F58518")
    axes[0].set_title("Cancellation Rate by Deposit Policy")
    axes[0].set_xlabel("Cancellation Rate (%)")
    axes[0].set_ylabel("")
    for idx, val in enumerate(pol_df):
        axes[0].text(val + 0.5, idx, f"{val:.1f}%", va="center", fontsize=9)

    ch_df = df.groupby("channel_name")["is_cancelled"].mean().mul(100).sort_values()
    ch_df.plot(kind="barh", ax=axes[1], color="#54A24B")
    axes[1].set_title("Cancellation Rate by Booking Channel")
    axes[1].set_xlabel("Cancellation Rate (%)")
    axes[1].set_ylabel("")
    for idx, val in enumerate(ch_df):
        axes[1].text(val + 0.5, idx, f"{val:.1f}%", va="center", fontsize=9)

    fig.suptitle("Primary Cancellation Rate Across Key Segments", fontsize=13, y=1.02)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "03_cancellation_rate_by_policy_and_channel.png", bbox_inches="tight")
    plt.close(fig)

    # Chart 4: Distribution of Lead Time split by Cancellation Outcome
    fig, ax = plt.subplots(figsize=(9.5, 5))
    plot_df = df[df["booking_status"].isin(["Completed", "Cancelled"])].copy()
    sns.boxplot(data=plot_df, x="booking_status", y="lead_time_days", hue="booking_status", legend=False, palette=["#4C78A8", "#E45756"], ax=ax)
    ax.set_title("Lead Time Distribution: Completed vs. Cancelled Reservations")
    ax.set_xlabel("Booking Status")
    ax.set_ylabel("Lead Time (Days)")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "04_lead_time_by_outcome_boxplot.png")
    plt.close(fig)

    # Chart 5: Top & Bottom Hotel Properties by Cancellation Rate
    hotel_rates = (
        df.groupby("hotel_name")["is_cancelled"].mean().mul(100).sort_values(ascending=True)
    )
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#4C78A8" if v < hotel_rates.mean() else "#E45756" for v in hotel_rates.values]
    hotel_rates.plot(kind="barh", ax=ax, color=colors)
    ax.axvline(hotel_rates.mean(), color="#333333", linestyle="--", linewidth=1.2, label=f"Chain Avg ({hotel_rates.mean():.1f}%)")
    ax.set_title("Hotel Property Ranking by Cancellation Rate (Low to High)")
    ax.set_xlabel("Cancellation Rate (%)")
    ax.set_ylabel("")
    ax.legend(loc="lower right")
    for idx, val in enumerate(hotel_rates.values):
        ax.text(val + 0.3, idx, f"{val:.1f}%", va="center", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "05_hotel_ranking_cancellation_rate.png")
    plt.close(fig)

    # Chart 6: Two-Dimension Heatmap (Lead Time Bucket x Deposit Policy)
    pivot = df.pivot_table(
        index="policy_name",
        columns="lead_time_bucket",
        values="is_cancelled",
        aggfunc="mean",
        observed=True,
    ) * 100
    fig, ax = plt.subplots(figsize=(10, 4.8))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=0.5, cbar_kws={"label": "Cancellation Rate (%)"}, ax=ax)
    ax.set_title("Cancellation Rate (%) Heatmap: Deposit Policy × Lead Time Bucket")
    ax.set_xlabel("Lead Time Bucket")
    ax.set_ylabel("Deposit Policy")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "06_heatmap_policy_vs_lead_time.png")
    plt.close(fig)

    # Chart 7: Gross vs Net ADR & Revenue Lost by Channel
    ch_rev = (
        df.groupby("channel_name")
        .agg(
            realized_m=("realized_revenue_inr", lambda s: s.sum() / 1e6),
            lost_m=("cancellation_loss_inr", lambda s: s.sum() / 1e6),
            commission_m=("commission_inr", lambda s: s.sum() / 1e6),
        )
        .sort_values("realized_m", ascending=False)
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    ch_rev[["realized_m", "lost_m", "commission_m"]].plot(kind="bar", ax=ax, color=["#4C78A8", "#E45756", "#F58518"])
    ax.set_title("Realized Revenue, Cancellation Loss & Commission by Channel (INR Millions)")
    ax.set_xlabel("Booking Channel")
    ax.set_ylabel("INR (Millions)")
    ax.tick_params(axis="x", rotation=20)
    ax.legend(["Realized Revenue", "Cancellation Loss", "Channel Commission"])
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "07_revenue_loss_commission_by_channel.png")
    plt.close(fig)


def run_optional_baseline_model(df: pd.DataFrame) -> dict | None:
    """Optional stretch: Logistic Regression predicting synthetic cancellations."""
    try:
        from sklearn.compose import ColumnTransformer
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score
        from sklearn.model_selection import train_test_split
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import OneHotEncoder, StandardScaler
    except ImportError:
        print("scikit-learn not installed; skipping optional stretch classifier.")
        return None

    feature_cols = [
        "lead_time_days", "total_nights", "adr_inr", "special_requests",
        "parking_spaces", "previous_cancellations", "is_repeat_guest",
        "channel_name", "policy_name", "hotel_type", "loyalty_tier", "season",
    ]
    model_df = df[feature_cols + ["is_cancelled"]].dropna().copy()
    X = model_df[feature_cols]
    y = model_df["is_cancelled"].astype(int)

    num_cols = ["lead_time_days", "total_nights", "adr_inr", "special_requests", "parking_spaces", "previous_cancellations", "is_repeat_guest"]
    cat_cols = ["channel_name", "policy_name", "hotel_type", "loyalty_tier", "season"]

    pre = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ])
    pipe = Pipeline([
        ("prep", pre),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)),
    ])

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)
    pipe.fit(X_train, y_train)
    preds = pipe.predict(X_test)
    probs = pipe.predict_proba(X_test)[:, 1]

    metrics = {
        "model": "LogisticRegression (class_weight='balanced', optional stretch)",
        "disclaimer": "Describes associations in synthetic data only; must NOT drive decisions about individuals.",
        "precision": round(float(precision_score(y_test, preds, zero_division=0)), 3),
        "recall": round(float(recall_score(y_test, preds, zero_division=0)), 3),
        "f1_score": round(float(f1_score(y_test, preds, zero_division=0)), 3),
        "roc_auc": round(float(roc_auc_score(y_test, probs)), 3),
    }
    return metrics


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    df = load_merged()
    print(f"Loaded merged analytical table: {len(df):,} bookings, {df.shape[1]} columns")

    kpis = compute_kpis(df)
    model_metrics = run_optional_baseline_model(df)
    if model_metrics:
        kpis["optional_baseline_model"] = model_metrics

    kpi_path = REPORTS_DIR / "kpis.json"
    with kpi_path.open("w", encoding="utf-8") as f:
        json.dump(kpis, f, indent=2)
    print(f"Saved KPIs to: {kpi_path}")

    generate_charts(df)
    print(f"Saved 7 charts to: {CHARTS_DIR}")

    print("\n--- Key Computed KPIs ---")
    print(f"  Total Bookings:         {kpis['total_bookings']:,}")
    print(f"  Cancelled Bookings:     {kpis['cancelled_bookings']:,} ({kpis['cancellation_rate_pct']}%)")
    print(f"  No-Show Bookings:       {kpis['no_show_bookings']:,} ({kpis['no_show_rate_pct']}%)")
    print(f"  ADR / Net ADR (INR):    {kpis['adr_inr']:,.2f} / {kpis['net_adr_inr']:,.2f}")
    print(f"  Realized Revenue (INR): {kpis['realized_revenue_inr']:,.2f}")
    print(f"  Cancel Loss (INR):      {kpis['cancellation_loss_inr']:,.2f} ({kpis['revenue_loss_rate_pct']}%)")
    print(f"  Avg / Median Lead Time: {kpis['avg_lead_time_days']} / {kpis['median_lead_time_days']} days")
    print(f"  Avg Satisfaction:       {kpis['avg_guest_satisfaction']} / 5.0")
    if model_metrics:
        print(f"  Baseline Model AUC:     {model_metrics['roc_auc']} | P={model_metrics['precision']} R={model_metrics['recall']} F1={model_metrics['f1_score']}")


if __name__ == "__main__":
    main()
