"""
Clinical Workflow Cycle-Time & Bottleneck Analysis — Patient Referral Pathway
Author: Nicholas Steven
Target Role: Business Process & Data Analyst, University Health Network
Repo: github.com/nicholasstevenr/UHN-health-data-project

Computes step-by-step cycle times, flow efficiency, and bottleneck metrics
for a synthetic outpatient referral pathway. Outputs stakeholder-ready CSV.
"""

import pandas as pd
import numpy as np
from scipy import stats

PATHWAY_STEPS = [
    ("referral_sent_ts",       "acknowledged_ts",       "Step 1: Sent → Acknowledged",    "hours"),
    ("acknowledged_ts",        "scheduled_ts",          "Step 2: Acknowledged → Scheduled","days"),
    ("scheduled_ts",           "first_appt_ts",         "Step 3: Scheduled → Appointment", "days"),
    ("first_appt_ts",          "report_sent_ts",        "Step 4: Appointment → Report",    "days"),
]


# ── Load ──────────────────────────────────────────────────────────────────────

def load(path: str) -> pd.DataFrame:
    dt_cols = [s for s, _, _, _ in PATHWAY_STEPS] + [e for _, e, _, _ in PATHWAY_STEPS]
    return pd.read_csv(path, parse_dates=list(set(dt_cols)))


# ── Cycle-time computation ────────────────────────────────────────────────────

def compute_cycle_times(df: pd.DataFrame) -> pd.DataFrame:
    for start_col, end_col, label, unit in PATHWAY_STEPS:
        delta = (df[end_col] - df[start_col]).dt.total_seconds()
        if unit == "hours":
            df[f"ct_{label[:6]}"] = (delta / 3600).round(2)
        else:
            df[f"ct_{label[:6]}"] = (delta / 86400).round(2)

    ct_cols = [f"ct_{lbl[:6]}" for _, _, lbl, _ in PATHWAY_STEPS]
    df["total_pathway_days"] = (
        df[ct_cols[1:]].sum(axis=1) + df[ct_cols[0]] / 24
    ).round(2)
    return df


# ── Descriptive statistics per step ──────────────────────────────────────────

def step_statistics(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for start_col, end_col, label, unit in PATHWAY_STEPS:
        col = f"ct_{label[:6]}"
        if col not in df.columns:
            continue
        series = df[col].dropna()
        rows.append({
            "step":        label,
            "unit":        unit,
            "n":           len(series),
            "median":      series.median().round(2),
            "mean":        series.mean().round(2),
            "std":         series.std().round(2),
            "p10":         series.quantile(0.10).round(2),
            "p90":         series.quantile(0.90).round(2),
            "p90_p50":     (series.quantile(0.90) / series.median()).round(2),
            "pct_of_total": None,   # filled below
        })
    result = pd.DataFrame(rows)

    # Proportion of total pathway time (convert Step 1 hours → days)
    total_stats = result.copy()
    medians_days = total_stats["median"].copy()
    medians_days.iloc[0] /= 24  # hours → days for Step 1
    pathway_total = medians_days.sum()
    result["pct_of_total"] = (medians_days / pathway_total * 100).round(1)
    return result


# ── Flow efficiency (Little's Law) ────────────────────────────────────────────

def flow_efficiency(df: pd.DataFrame) -> dict:
    """
    Flow efficiency = value-add time / total elapsed time.
    Approximated as Step 3 (appointment itself) / total pathway time.
    """
    appt_col   = f"ct_{PATHWAY_STEPS[2][2][:6]}"   # Step 3
    total_col  = "total_pathway_days"
    if appt_col not in df.columns or total_col not in df.columns:
        return {}
    fe = (df[appt_col] / df[total_col]).mean()
    wip = len(df[df["report_sent_ts"].isna()])   # referrals still open
    throughput = len(df[df["report_sent_ts"].notna()]) / 30  # completed per day (30-day window)
    avg_lt = df[total_col].mean()
    littles_wip_check = throughput * avg_lt if throughput > 0 else np.nan

    return {
        "flow_efficiency_pct":   round(fe * 100, 1),
        "open_referrals_wip":    wip,
        "throughput_per_day":    round(throughput, 2),
        "avg_lead_time_days":    round(avg_lt, 1),
        "littles_law_wip_check": round(littles_wip_check, 1),
    }


# ── Bottleneck detection ───────────────────────────────────────────────────────

def detect_bottleneck(step_stats: pd.DataFrame) -> str:
    bottleneck_idx = step_stats["pct_of_total"].idxmax()
    row = step_stats.loc[bottleneck_idx]
    return (
        f"Bottleneck: {row['step']} — "
        f"{row['pct_of_total']}% of total pathway time, "
        f"median {row['median']} {row['unit']}, "
        f"P90/P50 ratio {row['p90_p50']}x"
    )


# ── Subspecialty breakdown ─────────────────────────────────────────────────────

def subspecialty_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    col = f"ct_{PATHWAY_STEPS[1][2][:6]}"   # Step 2 cycle time
    if col not in df.columns or "subspecialty" not in df.columns:
        return pd.DataFrame()
    return (
        df.groupby("subspecialty")[col]
        .agg(median="median", p90=lambda x: x.quantile(0.90), count="count")
        .reset_index()
        .sort_values("median", ascending=False)
        .round(2)
    )


# ── Export ────────────────────────────────────────────────────────────────────

def export(results: dict, outdir: str = "output") -> None:
    import os; os.makedirs(outdir, exist_ok=True)
    for name, obj in results.items():
        if isinstance(obj, pd.DataFrame):
            obj.to_csv(f"{outdir}/{name}.csv", index=False)
            print(f"  Saved {len(obj)} rows → output/{name}.csv")
        elif isinstance(obj, dict):
            pd.DataFrame([obj]).to_csv(f"{outdir}/{name}.csv", index=False)
            print(f"  Saved metrics → output/{name}.csv")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    df = load("data/referral_pathway_synthetic.csv")
    df = compute_cycle_times(df)

    step_stats   = step_statistics(df)
    flow_metrics = flow_efficiency(df)
    subspec      = subspecialty_breakdown(df)

    print("── Step-by-Step Statistics ──")
    print(step_stats[["step","median","p90","p90_p50","pct_of_total"]].to_string(index=False))
    print(f"\n{detect_bottleneck(step_stats)}")
    print(f"\nFlow efficiency: {flow_metrics.get('flow_efficiency_pct')}%")
    print(f"Open referrals (WIP): {flow_metrics.get('open_referrals_wip')}")

    export({
        "step_cycle_time_statistics": step_stats,
        "flow_efficiency_metrics":    flow_metrics,
        "subspecialty_breakdown":     subspec,
        "referral_records_with_ct":   df,
    })
