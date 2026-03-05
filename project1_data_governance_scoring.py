"""
Hospital Data Governance Dashboard — Data Quality & Stewardship Scoring
Author: Nicholas Steven
Target Role: Business Process & Data Analyst, University Health Network
Repo: github.com/nicholasstevenr/UHN-health-data-project

Scores hospital data domains across governance dimensions (completeness,
timeliness, accuracy, ownership clarity) and tracks open issues over time.
Outputs feed a Looker Studio governance dashboard.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

TODAY = datetime.now().date()

# Source systems in scope
SOURCE_SYSTEMS = ["EMR", "ADT", "Laboratory", "Pharmacy", "Scheduling"]
GOVERNANCE_DIMENSIONS = ["completeness", "timeliness", "accuracy", "ownership_clarity"]


# ── 1. Load metadata registry ─────────────────────────────────────────────────

def load_metadata_registry(path: str) -> pd.DataFrame:
    """
    Loads data element registry with columns:
    system, domain, element_name, is_required, data_steward,
    last_validated_date, last_updated_date, sla_days
    """
    df = pd.read_csv(path, parse_dates=["last_validated_date", "last_updated_date"])
    return df


def load_issues(path: str) -> pd.DataFrame:
    """
    Loads open data quality issues with columns:
    issue_id, system, domain, description, severity,
    raised_date, resolved_date, assigned_to
    """
    df = pd.read_csv(path, parse_dates=["raised_date", "resolved_date"])
    return df


# ── 2. Score each governance dimension ───────────────────────────────────────

def score_completeness(df: pd.DataFrame, records_sample: pd.DataFrame) -> pd.DataFrame:
    """
    Completeness = % of required fields populated in a sample of actual records.
    """
    required = df[df["is_required"] == True]["element_name"].tolist()
    if not required or records_sample.empty:
        return pd.DataFrame()

    scores = []
    for system in SOURCE_SYSTEMS:
        sys_required = df[(df["system"] == system) & (df["is_required"])]["element_name"].tolist()
        sys_records  = records_sample[records_sample["system"] == system]
        if sys_records.empty or not sys_required:
            continue
        available = [c for c in sys_required if c in sys_records.columns]
        if not available:
            continue
        completeness = sys_records[available].notna().mean().mean()
        scores.append({"system": system, "dimension": "completeness",
                        "score": round(completeness * 100, 1)})
    return pd.DataFrame(scores)


def score_timeliness(df: pd.DataFrame) -> pd.DataFrame:
    """
    Timeliness = % of records updated within their expected SLA window.
    """
    df = df.copy()
    df["days_since_update"] = (pd.Timestamp(TODAY) - df["last_updated_date"]).dt.days
    df["within_sla"] = df["days_since_update"] <= df["sla_days"]

    scores = (
        df.groupby("system")["within_sla"]
        .mean()
        .reset_index()
        .rename(columns={"within_sla": "score"})
    )
    scores["score"] = (scores["score"] * 100).round(1)
    scores["dimension"] = "timeliness"
    return scores


def score_ownership_clarity(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ownership clarity = % of data elements with an assigned steward.
    """
    scores = (
        df.groupby("system")["data_steward"]
        .apply(lambda x: x.notna().mean() * 100)
        .reset_index()
        .rename(columns={"data_steward": "score"})
    )
    scores["score"] = scores["score"].round(1)
    scores["dimension"] = "ownership_clarity"
    return scores


def score_accuracy(df: pd.DataFrame, validation_results: pd.DataFrame) -> pd.DataFrame:
    """
    Accuracy = % of records passing business rule validation checks.
    """
    scores = (
        validation_results.groupby("system")["passed_validation"]
        .mean()
        .reset_index()
        .rename(columns={"passed_validation": "score"})
    )
    scores["score"] = (scores["score"] * 100).round(1)
    scores["dimension"] = "accuracy"
    return scores


# ── 3. Composite governance health score ─────────────────────────────────────

WEIGHTS = {"completeness": 0.30, "timeliness": 0.25,
           "accuracy": 0.30, "ownership_clarity": 0.15}

def composite_score(all_scores: pd.DataFrame) -> pd.DataFrame:
    pivot = all_scores.pivot_table(
        index="system", columns="dimension", values="score"
    ).reset_index()

    for dim, w in WEIGHTS.items():
        if dim not in pivot.columns:
            pivot[dim] = 75.0  # Default for missing dimensions

    pivot["composite_health_score"] = sum(
        pivot[dim] * w for dim, w in WEIGHTS.items()
    ).round(1)

    pivot["health_rating"] = pivot["composite_health_score"].apply(
        lambda s: "Good" if s >= 85 else ("Moderate" if s >= 70 else "Needs Attention")
    )
    return pivot


# ── 4. Issue tracking & aging analysis ────────────────────────────────────────

def issue_aging(issues: pd.DataFrame) -> pd.DataFrame:
    open_issues = issues[issues["resolved_date"].isna()].copy()
    open_issues["days_open"] = (pd.Timestamp(TODAY) - open_issues["raised_date"]).dt.days
    open_issues["age_band"] = pd.cut(
        open_issues["days_open"],
        bins=[0, 7, 14, 30, 999],
        labels=["0-7 days", "8-14 days", "15-30 days", "31+ days (escalate)"]
    )
    summary = (
        open_issues.groupby(["system", "severity", "age_band"])
        .size()
        .reset_index(name="open_issue_count")
    )
    escalation_pct = (
        (open_issues["days_open"] > 30).mean() * 100
    ).round(1)
    print(f"Issues open > 30 days: {escalation_pct}% — review escalation protocol")
    return open_issues, summary


# ── 5. Export for Looker Studio ───────────────────────────────────────────────

def export(results: dict, outdir: str = "output") -> None:
    import os; os.makedirs(outdir, exist_ok=True)
    for name, df in results.items():
        path = f"{outdir}/{name}.csv"
        df.to_csv(path, index=False)
        print(f"  Exported {len(df)} rows → {path}")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    registry   = load_metadata_registry("data/metadata_registry.csv")
    issues     = load_issues("data/data_quality_issues.csv")

    timeliness  = score_timeliness(registry)
    ownership   = score_ownership_clarity(registry)

    all_scores  = pd.concat([timeliness, ownership], ignore_index=True)
    health      = composite_score(all_scores)
    open_issues, issue_summary = issue_aging(issues)

    print("\n── Data Health Scorecard ──")
    print(health[["system", "composite_health_score", "health_rating"]].to_string(index=False))

    export({
        "governance_scores_by_dimension": all_scores,
        "composite_health_scorecard":     health,
        "open_issues_detail":             open_issues,
        "issue_aging_summary":            issue_summary,
    })
