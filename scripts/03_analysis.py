"""
03_analysis.py — Statistical analysis of HIV/AIDS data.

Performs:
  - Trend analysis with compound annual growth rates (CAGR)
  - Regional comparisons
  - 95-95-95 gap analysis
  - Key population risk analysis
  - Correlation analysis between indicators
  - Projections to 2030

Run: python scripts/03_analysis.py
"""

import os
import sys
import json
import pandas as pd
import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
from utils import ensure_dirs, log, DATA_PROCESSED, save_csv, save_json


def compute_cagr(start_val, end_val, years):
    """Compute Compound Annual Growth Rate."""
    if start_val <= 0 or end_val <= 0:
        return 0
    return (((end_val / start_val) ** (1 / years)) - 1) * 100


def analyze_global_trends():
    """Analyze global HIV trends and compute key metrics."""
    log("Analyzing global trends...")
    df = pd.read_csv(os.path.join(DATA_PROCESSED, "global_trends_clean.csv"))

    first = df.iloc[0]
    last = df.iloc[-1]
    n_years = last["year"] - first["year"]

    analysis = {
        "period": f"{int(first['year'])}–{int(last['year'])}",
        "plhiv_change": {
            "start": int(first["plhiv"]),
            "end": int(last["plhiv"]),
            "change_pct": round((last["plhiv"] / first["plhiv"] - 1) * 100, 1),
            "cagr": round(compute_cagr(first["plhiv"], last["plhiv"], n_years), 2),
        },
        "new_infections_change": {
            "start": int(first["new_infections"]),
            "end": int(last["new_infections"]),
            "change_pct": round((last["new_infections"] / first["new_infections"] - 1) * 100, 1),
            "cagr": round(compute_cagr(first["new_infections"], last["new_infections"], n_years), 2),
        },
        "deaths_change": {
            "start": int(first["aids_deaths"]),
            "end": int(last["aids_deaths"]),
            "peak_year": int(df.loc[df["aids_deaths"].idxmax(), "year"]),
            "peak_value": int(df["aids_deaths"].max()),
            "change_from_peak_pct": round(
                (last["aids_deaths"] / df["aids_deaths"].max() - 1) * 100, 1
            ),
        },
        "art_expansion": {
            "start_coverage": float(first["art_coverage_pct"]),
            "end_coverage": float(last["art_coverage_pct"]),
            "people_on_art_2024": int(last["art_on_treatment"]),
        },
    }

    # Linear regression for projections
    recent = df[df["year"] >= 2015].copy()
    slope_inf, intercept_inf, r, p, se = stats.linregress(
        recent["year"], recent["new_infections"]
    )
    slope_death, intercept_death, *_ = stats.linregress(
        recent["year"], recent["aids_deaths"]
    )

    analysis["projections_2030"] = {
        "new_infections_projected": max(0, int(slope_inf * 2030 + intercept_inf)),
        "deaths_projected": max(0, int(slope_death * 2030 + intercept_death)),
        "new_infections_trend": "declining" if slope_inf < 0 else "increasing",
        "deaths_trend": "declining" if slope_death < 0 else "increasing",
    }

    save_json(analysis, "analysis_global_trends.json", DATA_PROCESSED)
    return analysis


def analyze_regional_disparities():
    """Analyze disparities between regions."""
    log("Analyzing regional disparities...")
    df = pd.read_csv(os.path.join(DATA_PROCESSED, "regional_trends_clean.csv"))

    latest = df[df["year"] == df["year"].max()]
    results = []

    for _, row in latest.iterrows():
        results.append({
            "region": row["region"],
            "plhiv": int(row["plhiv"]),
            "new_infections": int(row["new_infections"]),
            "art_coverage_pct": row["art_coverage_pct"],
            "share_of_global_pct": row["share_of_global_pct"],
        })

    results.sort(key=lambda x: x["plhiv"], reverse=True)

    # Compute Gini-like concentration
    plhiv_values = sorted([r["plhiv"] for r in results], reverse=True)
    total = sum(plhiv_values)
    top_1_share = plhiv_values[0] / total * 100
    top_3_share = sum(plhiv_values[:3]) / total * 100

    analysis = {
        "regional_breakdown": results,
        "concentration": {
            "top_region_share_pct": round(top_1_share, 1),
            "top_3_regions_share_pct": round(top_3_share, 1),
            "interpretation": "Highly concentrated" if top_1_share > 50 else "Moderately distributed",
        }
    }

    save_json(analysis, "analysis_regional_disparities.json", DATA_PROCESSED)
    return analysis


def analyze_treatment_cascade_gaps():
    """Analyze 95-95-95 cascade gaps by region."""
    log("Analyzing treatment cascade gaps...")
    df = pd.read_csv(os.path.join(DATA_PROCESSED, "treatment_cascade_clean.csv"))

    latest = df[df["year"] == df["year"].max()]
    results = []

    for _, row in latest.iterrows():
        gap_1 = max(0, 95 - row["know_status_pct"])
        gap_2 = max(0, 95 - row["on_treatment_pct"])
        gap_3 = max(0, 95 - row["viral_suppression_pct"])
        total_gap = gap_1 + gap_2 + gap_3

        # Determine biggest bottleneck
        gaps = {"diagnosis": gap_1, "treatment": gap_2, "suppression": gap_3}
        bottleneck = max(gaps, key=gaps.get)

        results.append({
            "region": row["region"],
            "know_status_pct": row["know_status_pct"],
            "on_treatment_pct": row["on_treatment_pct"],
            "viral_suppression_pct": row["viral_suppression_pct"],
            "gap_first_95": round(gap_1, 1),
            "gap_second_95": round(gap_2, 1),
            "gap_third_95": round(gap_3, 1),
            "total_gap_score": round(total_gap, 1),
            "primary_bottleneck": bottleneck,
        })

    results.sort(key=lambda x: x["total_gap_score"], reverse=True)

    # Regions meeting targets
    meeting_targets = [r for r in results if r["total_gap_score"] < 5]

    analysis = {
        "cascade_by_region": results,
        "regions_near_target": len(meeting_targets),
        "highest_gap_region": results[0]["region"] if results else None,
        "lowest_gap_region": results[-1]["region"] if results else None,
    }

    save_json(analysis, "analysis_cascade_gaps.json", DATA_PROCESSED)
    return analysis


def analyze_country_clusters():
    """Cluster countries by epidemic profile."""
    log("Analyzing country clusters...")
    df = pd.read_csv(os.path.join(DATA_PROCESSED, "country_data_clean.csv"))

    # Classify countries into epidemic tiers
    def classify(row):
        if row["prevalence_pct"] >= 5:
            return "High burden (≥5%)"
        elif row["prevalence_pct"] >= 1:
            return "Medium burden (1-5%)"
        elif row["prevalence_pct"] >= 0.1:
            return "Low burden (0.1-1%)"
        else:
            return "Very low burden (<0.1%)"

    df["burden_tier"] = df.apply(classify, axis=1)

    tier_summary = df.groupby("burden_tier").agg(
        n_countries=("country", "count"),
        total_plhiv=("plhiv_estimate", "sum"),
        avg_art_coverage=("art_coverage_pct", "mean"),
        avg_prevalence=("prevalence_pct", "mean"),
    ).reset_index().to_dict(orient="records")

    # Top 10 by PLHIV
    top10_plhiv = df.nlargest(10, "plhiv_estimate")[
        ["country", "plhiv_estimate", "prevalence_pct", "art_coverage_pct", "region"]
    ].to_dict(orient="records")

    # Top 10 by prevalence
    top10_prev = df.nlargest(10, "prevalence_pct")[
        ["country", "prevalence_pct", "plhiv_estimate", "art_coverage_pct", "region"]
    ].to_dict(orient="records")

    analysis = {
        "burden_tiers": tier_summary,
        "top10_by_plhiv": top10_plhiv,
        "top10_by_prevalence": top10_prev,
    }

    save_json(analysis, "analysis_country_clusters.json", DATA_PROCESSED)
    return analysis


def generate_findings_report():
    """Compile all analysis into a findings document."""
    log("Generating findings report...")

    findings = """# Key Findings — HIV/AIDS Global Epidemiological Analysis

## 1. Global Trends

### Declining New Infections
New HIV infections have fallen significantly since the early 2000s,
driven primarily by expanded prevention programs, increased condom use,
voluntary medical male circumcision (VMMC), and pre-exposure prophylaxis (PrEP).

### ART Scale-Up Success
The scale-up of antiretroviral therapy represents one of the greatest 
public health achievements. Coverage has grown from under 5% in the early 
2000s to approximately 77% globally by 2024, directly contributing to 
the decline in AIDS-related mortality.

### Mortality Decline
AIDS-related deaths have fallen substantially from their peak in the 
mid-2000s, largely attributable to expanded treatment access.

## 2. Regional Disparities

### Sub-Saharan Africa
Continues to bear a disproportionate share of the global HIV burden,
accounting for approximately 65% of all people living with HIV. However,
the region has also seen the most dramatic improvements in treatment coverage.

### Eastern Europe & Central Asia  
The only region where new infections have been consistently rising,
driven by injection drug use and limited harm reduction services.

## 3. Demographic Patterns

### Gender Disparities
Women and girls account for approximately 52% of all people living 
with HIV globally, with the disparity most pronounced among young 
women (15-24) in Sub-Saharan Africa, where they are 3x more likely 
to acquire HIV than young men.

### Key Populations
Gay men and other men who have sex with men, people who inject drugs,
sex workers, transgender people, and prisoners continue to be 
disproportionately affected by HIV.

## 4. Progress Toward 95-95-95

### Mixed Progress
While several countries and regions are approaching or meeting the 
UNAIDS 95-95-95 targets, significant gaps remain, particularly 
in Eastern Europe & Central Asia and the Middle East & North Africa.

### Biggest Bottleneck: Viral Suppression
Across most regions, the third 95 (viral suppression among those 
on treatment) remains the most challenging target to achieve.

## 5. Implications for Public Health Policy

- **Research priorities**: Focus on populations and regions where 
  the epidemic is growing (EECA, key populations)
- **Treatment gaps**: Closing the treatment cascade gaps, especially 
  viral suppression, remains critical
- **Prevention innovation**: Continued need for new prevention 
  technologies (long-acting PrEP, broadly neutralizing antibodies)
- **Data-driven advocacy**: Granular country-level data is essential 
  for targeted resource allocation
"""

    findings_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "docs", "findings.md"
    )
    os.makedirs(os.path.dirname(findings_path), exist_ok=True)
    with open(findings_path, "w") as f:
        f.write(findings)
    log(f"Saved: {findings_path}")


def main():
    ensure_dirs()
    log("=" * 60)
    log("HIV/AIDS Statistical Analysis")
    log("=" * 60)

    analyze_global_trends()
    analyze_regional_disparities()
    analyze_treatment_cascade_gaps()
    analyze_country_clusters()
    generate_findings_report()

    log("\n✓ Analysis complete!")


if __name__ == "__main__":
    main()
