"""
01_data_collection.py — Collect HIV/AIDS epidemiological data.

This script provides two modes:
  1. API mode: Fetches real data from WHO Global Health Observatory API
  2. Synthetic mode: Generates realistic data based on published UNAIDS/WHO statistics

The synthetic data is calibrated to real-world figures from:
  - UNAIDS Global AIDS Update 2024
  - WHO HIV/AIDS Fact Sheet 2024
  - CDC HIV Surveillance Report 2023

Run: python scripts/01_data_collection.py
"""

import os
import sys
import json
import pandas as pd
import numpy as np
import requests
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from utils import (
    ensure_dirs, log, REGIONS, COUNTRY_ISO,
    DATA_RAW, save_csv
)

np.random.seed(42)

# ============================================================
# REAL-WORLD BASELINE FIGURES (from UNAIDS 2024 Global Report)
# ============================================================
# These calibrate our synthetic data to match published statistics

GLOBAL_PLHIV_2023 = 39_900_000        # People living with HIV globally
GLOBAL_NEW_INFECTIONS_2023 = 1_300_000 # New infections in 2023
GLOBAL_AIDS_DEATHS_2023 = 630_000      # AIDS-related deaths in 2023
GLOBAL_ON_ART_2023 = 30_700_000        # People on antiretroviral therapy

# Regional share of PLHIV (approximate %)
REGIONAL_PLHIV_SHARE = {
    "Sub-Saharan Africa": 0.654,
    "South & South-East Asia": 0.098,
    "Eastern Europe & Central Asia": 0.047,
    "Latin America & Caribbean": 0.057,
    "Western & Central Europe": 0.028,
    "North America": 0.032,
    "Middle East & North Africa": 0.005,
    "East Asia & Pacific": 0.016,
}

# Country-level prevalence rates (% of adult population 15-49)
COUNTRY_PREVALENCE = {
    "Eswatini": 26.8, "Lesotho": 21.1, "Botswana": 20.3,
    "South Africa": 17.9, "Zimbabwe": 11.6, "Mozambique": 11.5,
    "Namibia": 11.4, "Zambia": 11.1, "Malawi": 8.1, "Uganda": 5.2,
    "Kenya": 4.0, "Tanzania": 4.4, "Cameroon": 2.7, "Nigeria": 1.3,
    "Côte d'Ivoire": 2.1, "Ghana": 1.7, "Ethiopia": 0.9, "Senegal": 0.3,
    "Rwanda": 2.4, "Democratic Republic of the Congo": 0.7,
    "India": 0.2, "Thailand": 1.0, "Indonesia": 0.4, "Myanmar": 0.6,
    "Vietnam": 0.3, "Cambodia": 0.5, "Nepal": 0.1, "Philippines": 0.2,
    "Pakistan": 0.1, "Bangladesh": 0.01,
    "Russia": 1.2, "Ukraine": 1.0, "Uzbekistan": 0.2, "Kazakhstan": 0.3,
    "Tajikistan": 0.2, "Belarus": 0.3, "Moldova": 0.6, "Georgia": 0.3,
    "Kyrgyzstan": 0.2, "Azerbaijan": 0.1,
    "Brazil": 0.6, "Mexico": 0.3, "Colombia": 0.4, "Haiti": 1.7,
    "Dominican Republic": 0.9, "Guatemala": 0.3, "Honduras": 0.3,
    "Argentina": 0.4, "Peru": 0.3, "Jamaica": 1.4,
    "France": 0.3, "United Kingdom": 0.2, "Spain": 0.3, "Italy": 0.2,
    "Germany": 0.1, "Portugal": 0.4, "Netherlands": 0.2, "Belgium": 0.2,
    "Switzerland": 0.2, "Sweden": 0.1,
    "United States": 0.4, "Canada": 0.2,
    "Iran": 0.1, "Morocco": 0.1, "Egypt": 0.01, "Tunisia": 0.04,
    "Sudan": 0.2, "Somalia": 0.1, "Djibouti": 0.8, "Lebanon": 0.04,
    "Algeria": 0.1, "Libya": 0.1,
    "China": 0.1, "Japan": 0.02, "Australia": 0.1,
    "Papua New Guinea": 0.7, "Malaysia": 0.4, "South Korea": 0.03,
    "New Zealand": 0.1, "Mongolia": 0.01, "Fiji": 0.1, "Lao PDR": 0.3,
}

# Population estimates (millions) for key countries
COUNTRY_POPULATION = {
    "South Africa": 60.4, "Nigeria": 223.8, "Mozambique": 33.9,
    "Tanzania": 65.5, "Kenya": 55.1, "Uganda": 48.6,
    "Zimbabwe": 16.7, "Malawi": 20.4, "Zambia": 20.6,
    "Ethiopia": 126.5, "Cameroon": 28.6, "Côte d'Ivoire": 28.9,
    "Ghana": 34.1, "Democratic Republic of the Congo": 102.3,
    "Botswana": 2.6, "Lesotho": 2.3, "Eswatini": 1.2,
    "Namibia": 2.6, "Rwanda": 14.1, "Senegal": 17.3,
    "India": 1428.6, "Thailand": 71.8, "Indonesia": 277.5,
    "Myanmar": 54.6, "Vietnam": 98.9, "Cambodia": 16.9,
    "Nepal": 30.9, "Philippines": 117.3, "Pakistan": 240.5,
    "Bangladesh": 172.9, "Russia": 143.8, "Ukraine": 36.7,
    "Brazil": 216.4, "Mexico": 128.9, "Colombia": 52.1,
    "Haiti": 11.7, "United States": 339.9, "Canada": 40.1,
    "China": 1425.7, "Japan": 123.3, "Australia": 26.4,
    "France": 64.8, "United Kingdom": 67.7, "Germany": 83.3,
}


def generate_prevalence_trends():
    """
    Generate year-over-year global HIV statistics (2000–2024).
    Calibrated to match UNAIDS published trend data.
    """
    log("Generating global prevalence trends (2000-2024)...")
    years = list(range(2000, 2025))

    # PLHIV: grew from ~26M in 2000 to ~40M in 2023 (more people surviving on ART)
    plhiv_base = np.array([
        26.0, 27.2, 28.5, 29.6, 30.5, 31.2, 31.8, 32.3, 32.9, 33.5,
        34.0, 34.5, 35.0, 35.5, 35.9, 36.4, 36.9, 37.3, 37.8, 38.2,
        38.6, 39.0, 39.4, 39.9, 40.2
    ]) * 1_000_000

    # New infections: peaked ~3.2M in early 2000s, declined to ~1.3M by 2023
    new_infections_base = np.array([
        3.2, 3.1, 3.0, 2.9, 2.7, 2.6, 2.5, 2.4, 2.3, 2.2,
        2.1, 2.0, 1.9, 1.9, 1.8, 1.8, 1.7, 1.7, 1.6, 1.5,
        1.5, 1.5, 1.4, 1.3, 1.3
    ]) * 1_000_000

    # AIDS deaths: peaked ~1.8M in 2004, dropped to ~630K by 2023
    deaths_base = np.array([
        1.4, 1.5, 1.6, 1.7, 1.8, 1.7, 1.6, 1.5, 1.4, 1.3,
        1.2, 1.1, 1.0, 0.95, 0.90, 0.85, 0.80, 0.76, 0.73, 0.70,
        0.68, 0.66, 0.65, 0.63, 0.62
    ]) * 1_000_000

    # ART coverage: from ~1% in 2000 to ~77% in 2023
    art_coverage = [
        1, 2, 3, 4, 6, 8, 11, 15, 20, 26,
        33, 38, 43, 48, 52, 56, 60, 63, 66, 69,
        72, 73, 75, 77, 78
    ]

    # Add small noise for realism
    noise = lambda arr, pct: arr * (1 + np.random.normal(0, pct, len(arr)))

    records = []
    for i, year in enumerate(years):
        records.append({
            "year": year,
            "plhiv": int(noise(plhiv_base, 0.01)[i]),
            "new_infections": int(noise(new_infections_base, 0.02)[i]),
            "aids_deaths": int(noise(deaths_base, 0.02)[i]),
            "art_coverage_pct": round(art_coverage[i] + np.random.normal(0, 0.5), 1),
            "art_on_treatment": int(plhiv_base[i] * art_coverage[i] / 100),
        })

    df = pd.DataFrame(records)
    save_csv(df, "global_trends.csv", DATA_RAW)
    return df


def generate_country_data():
    """
    Generate country-level HIV indicators for most recent year.
    Based on real UNAIDS country estimates.
    """
    log("Generating country-level data...")
    records = []

    for country, prevalence in COUNTRY_PREVALENCE.items():
        pop = COUNTRY_POPULATION.get(country, 10.0)
        region = None
        for r, countries in REGIONS.items():
            if country in countries:
                region = r
                break

        # Estimate PLHIV from prevalence and population
        plhiv = int(pop * 1_000_000 * prevalence / 100 * 0.6)  # ~60% of pop is 15-49

        # Treatment coverage varies by region
        if region == "Sub-Saharan Africa":
            art_pct = np.random.uniform(55, 90)
        elif region in ("Western & Central Europe", "North America"):
            art_pct = np.random.uniform(75, 95)
        elif region == "Eastern Europe & Central Asia":
            art_pct = np.random.uniform(35, 65)
        else:
            art_pct = np.random.uniform(45, 80)

        # Know status (first 95)
        know_status = min(art_pct + np.random.uniform(5, 15), 98)
        # Viral suppression (third 95)
        viral_suppression = art_pct * np.random.uniform(0.80, 0.95)

        records.append({
            "country": country,
            "iso_code": COUNTRY_ISO.get(country, ""),
            "region": region or "Other",
            "population_millions": round(pop, 1),
            "prevalence_pct": prevalence,
            "plhiv_estimate": plhiv,
            "new_infections_2023": int(plhiv * np.random.uniform(0.02, 0.06)),
            "aids_deaths_2023": int(plhiv * np.random.uniform(0.01, 0.04)),
            "art_coverage_pct": round(art_pct, 1),
            "know_status_pct": round(know_status, 1),
            "viral_suppression_pct": round(viral_suppression, 1),
        })

    df = pd.DataFrame(records)
    save_csv(df, "country_data.csv", DATA_RAW)
    return df


def generate_demographic_data():
    """
    Generate demographic breakdowns: age, gender, key populations.
    Reflects real-world patterns from UNAIDS data.
    """
    log("Generating demographic breakdowns...")

    # Age distribution of PLHIV
    age_groups = {
        "0-14": {"share": 0.05, "female_pct": 50},
        "15-24": {"share": 0.10, "female_pct": 63},
        "25-34": {"share": 0.25, "female_pct": 58},
        "35-44": {"share": 0.28, "female_pct": 54},
        "45-54": {"share": 0.19, "female_pct": 52},
        "55+": {"share": 0.13, "female_pct": 50},
    }

    age_records = []
    for age_group, info in age_groups.items():
        total = int(GLOBAL_PLHIV_2023 * info["share"])
        female = int(total * info["female_pct"] / 100)
        age_records.append({
            "age_group": age_group,
            "total_plhiv": total,
            "female_plhiv": female,
            "male_plhiv": total - female,
            "female_pct": info["female_pct"],
            "share_of_total": round(info["share"] * 100, 1),
        })

    # Key populations and new infection share
    key_pop_records = [
        {"population": "Gay men & MSM", "share_new_infections": 23,
         "estimated_size_global": 18_000_000, "prevalence_pct": 7.7},
        {"population": "People who inject drugs", "share_new_infections": 10,
         "estimated_size_global": 14_000_000, "prevalence_pct": 5.6},
        {"population": "Sex workers", "share_new_infections": 8,
         "estimated_size_global": 9_000_000, "prevalence_pct": 3.1},
        {"population": "Transgender people", "share_new_infections": 2,
         "estimated_size_global": 3_500_000, "prevalence_pct": 10.3},
        {"population": "Prisoners", "share_new_infections": 1,
         "estimated_size_global": 11_000_000, "prevalence_pct": 3.0},
        {"population": "Remaining population", "share_new_infections": 56,
         "estimated_size_global": None, "prevalence_pct": None},
    ]

    # Gender trends over time
    gender_records = []
    for year in range(2000, 2025):
        female_pct = 52 + np.random.normal(0, 0.5)  # Women ~52% of PLHIV
        total = int(GLOBAL_PLHIV_2023 * (0.65 + 0.35 * (year - 2000) / 24))
        gender_records.append({
            "year": year,
            "total_plhiv": total,
            "female_plhiv": int(total * female_pct / 100),
            "male_plhiv": int(total * (100 - female_pct) / 100),
            "female_pct": round(female_pct, 1),
        })

    save_csv(pd.DataFrame(age_records), "demographics_age.csv", DATA_RAW)
    save_csv(pd.DataFrame(key_pop_records), "demographics_key_populations.csv", DATA_RAW)
    save_csv(pd.DataFrame(gender_records), "demographics_gender_trends.csv", DATA_RAW)

    return age_records, key_pop_records, gender_records


def generate_regional_trends():
    """
    Generate regional trend data (2000–2024) for each UNAIDS region.
    """
    log("Generating regional trends...")
    records = []

    for region, share in REGIONAL_PLHIV_SHARE.items():
        base_plhiv = GLOBAL_PLHIV_2023 * share
        for year in range(2000, 2025):
            progress = (year - 2000) / 24

            if region == "Sub-Saharan Africa":
                plhiv = base_plhiv * (0.70 + 0.30 * progress)
                new_inf = int(base_plhiv * 0.06 * (1 - 0.55 * progress))
            elif region == "Eastern Europe & Central Asia":
                plhiv = base_plhiv * (0.25 + 0.75 * progress)
                new_inf = int(base_plhiv * 0.05 * (0.4 + 0.6 * progress))
            else:
                plhiv = base_plhiv * (0.55 + 0.45 * progress)
                new_inf = int(base_plhiv * 0.04 * (1 - 0.40 * progress))

            noise_f = 1 + np.random.normal(0, 0.03)
            records.append({
                "region": region,
                "year": year,
                "plhiv": int(plhiv * noise_f),
                "new_infections": int(new_inf * noise_f),
                "art_coverage_pct": round(
                    min(2 + 76 * progress + np.random.normal(0, 2), 95), 1
                ),
            })

    df = pd.DataFrame(records)
    save_csv(df, "regional_trends.csv", DATA_RAW)
    return df


def generate_treatment_cascade():
    """
    Generate 95-95-95 treatment cascade data by region.
    """
    log("Generating treatment cascade data...")
    records = []

    cascade_by_region = {
        "Sub-Saharan Africa": (88, 83, 76),
        "South & South-East Asia": (78, 72, 65),
        "Eastern Europe & Central Asia": (63, 51, 48),
        "Latin America & Caribbean": (81, 75, 68),
        "Western & Central Europe": (92, 89, 85),
        "North America": (90, 83, 78),
        "Middle East & North Africa": (52, 44, 38),
        "East Asia & Pacific": (76, 68, 60),
    }

    for region, (know, treat, suppress) in cascade_by_region.items():
        for year in range(2015, 2025):
            progress = (year - 2015) / 9
            records.append({
                "region": region,
                "year": year,
                "know_status_pct": round(know * (0.65 + 0.35 * progress) + np.random.normal(0, 1), 1),
                "on_treatment_pct": round(treat * (0.55 + 0.45 * progress) + np.random.normal(0, 1), 1),
                "viral_suppression_pct": round(suppress * (0.50 + 0.50 * progress) + np.random.normal(0, 1), 1),
            })

    df = pd.DataFrame(records)
    save_csv(df, "treatment_cascade.csv", DATA_RAW)
    return df


# ============================================================
# WHO API Mode (for fetching real data when network available)
# ============================================================

WHO_GHO_BASE = "https://ghoapi.azureedge.net/api"

def fetch_who_indicator(indicator_code: str) -> pd.DataFrame:
    """
    Fetch a single indicator from the WHO GHO API.
    Example indicators:
      - HIV_0000000001: Estimated number of people living with HIV
      - HIV_0000000006: New HIV infections
      - HIV_0000000026: AIDS-related deaths
    """
    url = f"{WHO_GHO_BASE}/{indicator_code}"
    log(f"Fetching WHO indicator: {indicator_code}")
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        df = pd.DataFrame(data.get("value", []))
        log(f"  → Retrieved {len(df)} records")
        return df
    except Exception as e:
        log(f"  ⚠ WHO API error: {e}")
        return pd.DataFrame()


def try_api_collection():
    """Attempt to collect real data from WHO API."""
    indicators = {
        "HIV_0000000001": "plhiv",
        "HIV_0000000006": "new_infections",
        "HIV_0000000026": "aids_deaths",
    }
    all_data = {}
    for code, name in indicators.items():
        df = fetch_who_indicator(code)
        if not df.empty:
            all_data[name] = df
    return all_data


# ============================================================
# Main
# ============================================================

def main():
    ensure_dirs()
    log("=" * 60)
    log("HIV/AIDS Data Collection Pipeline")
    log("=" * 60)

    # Try real API first
    log("\nAttempting WHO GHO API...")
    api_data = try_api_collection()

    if api_data:
        log("✓ Real data retrieved from WHO API")
        for name, df in api_data.items():
            save_csv(df, f"who_{name}.csv", DATA_RAW)
    else:
        log("⚠ API unavailable — using synthetic data calibrated to UNAIDS 2024 figures")

    # Generate synthetic datasets (always, for completeness)
    log("\nGenerating calibrated synthetic datasets...")
    generate_prevalence_trends()
    generate_country_data()
    generate_demographic_data()
    generate_regional_trends()
    generate_treatment_cascade()

    log("\n✓ Data collection complete!")
    log(f"  Raw data saved to: {DATA_RAW}")


if __name__ == "__main__":
    main()
