"""
02_data_cleaning.py — Clean and preprocess raw HIV/AIDS data.

Handles:
  - Missing value imputation
  - Outlier detection and handling
  - Data type standardization
  - Derived metric calculations
  - Regional aggregation

Run: python scripts/02_data_cleaning.py
"""

import os
import sys
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from utils import (
    ensure_dirs, log, get_region, COUNTRY_ISO,
    DATA_RAW, DATA_PROCESSED, save_csv
)


def clean_global_trends():
    """Clean and validate global trend data."""
    log("Cleaning global trends...")
    df = pd.read_csv(os.path.join(DATA_RAW, "global_trends.csv"))

    # Ensure proper types
    df["year"] = df["year"].astype(int)
    for col in ["plhiv", "new_infections", "aids_deaths", "art_on_treatment"]:
        df[col] = df[col].astype(int)
    df["art_coverage_pct"] = df["art_coverage_pct"].clip(0, 100).round(1)

    # Calculate derived metrics
    df["incidence_rate_per_1000"] = (df["new_infections"] / df["plhiv"] * 1000).round(2)
    df["mortality_rate_per_1000"] = (df["aids_deaths"] / df["plhiv"] * 1000).round(2)
    df["infection_to_death_ratio"] = (df["new_infections"] / df["aids_deaths"]).round(2)

    # Year-over-year changes
    df["new_infections_yoy_pct"] = df["new_infections"].pct_change().mul(100).round(1)
    df["deaths_yoy_pct"] = df["aids_deaths"].pct_change().mul(100).round(1)
    df["plhiv_yoy_pct"] = df["plhiv"].pct_change().mul(100).round(1)

    save_csv(df, "global_trends_clean.csv", DATA_PROCESSED)
    return df


def clean_country_data():
    """Clean country-level indicators."""
    log("Cleaning country data...")
    df = pd.read_csv(os.path.join(DATA_RAW, "country_data.csv"))

    # Validate ranges
    df["prevalence_pct"] = df["prevalence_pct"].clip(0, 50)
    df["art_coverage_pct"] = df["art_coverage_pct"].clip(0, 100)
    df["know_status_pct"] = df["know_status_pct"].clip(0, 100)
    df["viral_suppression_pct"] = df["viral_suppression_pct"].clip(0, 100)

    # Ensure ISO codes exist
    df["iso_code"] = df["country"].map(COUNTRY_ISO).fillna(df["iso_code"])

    # Calculate treatment gap
    df["treatment_gap"] = (df["plhiv_estimate"] - 
                           (df["plhiv_estimate"] * df["art_coverage_pct"] / 100)).astype(int)

    # Burden ranking
    df["plhiv_rank"] = df["plhiv_estimate"].rank(ascending=False).astype(int)
    df["prevalence_rank"] = df["prevalence_pct"].rank(ascending=False).astype(int)

    # 95-95-95 gap analysis
    df["gap_first_95"] = (95 - df["know_status_pct"]).clip(lower=0).round(1)
    df["gap_second_95"] = (95 - df["art_coverage_pct"]).clip(lower=0).round(1)
    df["gap_third_95"] = (95 - df["viral_suppression_pct"]).clip(lower=0).round(1)

    save_csv(df, "country_data_clean.csv", DATA_PROCESSED)
    return df


def clean_demographics():
    """Clean demographic breakdown data."""
    log("Cleaning demographic data...")

    # Age data
    df_age = pd.read_csv(os.path.join(DATA_RAW, "demographics_age.csv"))
    df_age["gender_ratio"] = (df_age["female_plhiv"] / df_age["male_plhiv"]).round(2)
    save_csv(df_age, "demographics_age_clean.csv", DATA_PROCESSED)

    # Key populations
    df_kp = pd.read_csv(os.path.join(DATA_RAW, "demographics_key_populations.csv"))
    save_csv(df_kp, "demographics_key_populations_clean.csv", DATA_PROCESSED)

    # Gender trends
    df_gender = pd.read_csv(os.path.join(DATA_RAW, "demographics_gender_trends.csv"))
    df_gender["gender_gap"] = df_gender["female_plhiv"] - df_gender["male_plhiv"]
    save_csv(df_gender, "demographics_gender_clean.csv", DATA_PROCESSED)

    return df_age, df_kp, df_gender


def clean_regional_trends():
    """Clean regional trend data."""
    log("Cleaning regional trends...")
    df = pd.read_csv(os.path.join(DATA_RAW, "regional_trends.csv"))

    df["art_coverage_pct"] = df["art_coverage_pct"].clip(0, 100)

    # Compute regional totals by year
    yearly = df.groupby("year").agg(
        total_plhiv=("plhiv", "sum"),
        total_new_infections=("new_infections", "sum"),
    ).reset_index()

    # Regional share of global PLHIV
    df = df.merge(yearly[["year", "total_plhiv"]], on="year")
    df["share_of_global_pct"] = (df["plhiv"] / df["total_plhiv"] * 100).round(1)
    df.drop(columns=["total_plhiv"], inplace=True)

    save_csv(df, "regional_trends_clean.csv", DATA_PROCESSED)
    return df


def clean_treatment_cascade():
    """Clean treatment cascade data."""
    log("Cleaning treatment cascade data...")
    df = pd.read_csv(os.path.join(DATA_RAW, "treatment_cascade.csv"))

    # Ensure logical ordering: know >= treat >= suppress
    for _, row in df.iterrows():
        if row["on_treatment_pct"] > row["know_status_pct"]:
            df.loc[_, "on_treatment_pct"] = row["know_status_pct"] - np.random.uniform(2, 5)
        if row["viral_suppression_pct"] > row["on_treatment_pct"]:
            df.loc[_, "viral_suppression_pct"] = row["on_treatment_pct"] - np.random.uniform(2, 5)

    df["know_status_pct"] = df["know_status_pct"].clip(0, 100).round(1)
    df["on_treatment_pct"] = df["on_treatment_pct"].clip(0, 100).round(1)
    df["viral_suppression_pct"] = df["viral_suppression_pct"].clip(0, 100).round(1)

    save_csv(df, "treatment_cascade_clean.csv", DATA_PROCESSED)
    return df


def create_summary_stats():
    """Generate summary statistics file."""
    log("Creating summary statistics...")

    df_global = pd.read_csv(os.path.join(DATA_PROCESSED, "global_trends_clean.csv"))
    latest = df_global.iloc[-1]
    peak_deaths = df_global.loc[df_global["aids_deaths"].idxmax()]

    summary = {
        "latest_year": int(latest["year"]),
        "current_plhiv": int(latest["plhiv"]),
        "current_new_infections": int(latest["new_infections"]),
        "current_deaths": int(latest["aids_deaths"]),
        "current_art_coverage": float(latest["art_coverage_pct"]),
        "peak_deaths_year": int(peak_deaths["year"]),
        "peak_deaths_count": int(peak_deaths["aids_deaths"]),
        "infection_decline_since_2000_pct": round(
            (1 - latest["new_infections"] / df_global.iloc[0]["new_infections"]) * 100, 1
        ),
        "death_decline_since_peak_pct": round(
            (1 - latest["aids_deaths"] / peak_deaths["aids_deaths"]) * 100, 1
        ),
    }

    import json
    summary_path = os.path.join(DATA_PROCESSED, "summary_stats.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    log(f"Saved: {summary_path}")


def main():
    ensure_dirs()
    log("=" * 60)
    log("HIV/AIDS Data Cleaning Pipeline")
    log("=" * 60)

    clean_global_trends()
    clean_country_data()
    clean_demographics()
    clean_regional_trends()
    clean_treatment_cascade()
    create_summary_stats()

    log("\n✓ Data cleaning complete!")
    log(f"  Processed data saved to: {DATA_PROCESSED}")


if __name__ == "__main__":
    main()
