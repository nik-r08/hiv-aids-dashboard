"""
utils.py — Shared helper functions for HIV/AIDS data pipeline.
"""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime

# === Path Configuration ===
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW = os.path.join(PROJECT_ROOT, "data", "raw")
DATA_PROCESSED = os.path.join(PROJECT_ROOT, "data", "processed")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "dashboard", "data")

def ensure_dirs():
    """Create all necessary directories."""
    for d in [DATA_RAW, DATA_PROCESSED, OUTPUT_DIR]:
        os.makedirs(d, exist_ok=True)

def log(msg: str):
    """Simple timestamped logging."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")

# === Regional Mappings ===
REGIONS = {
    "Sub-Saharan Africa": [
        "South Africa", "Nigeria", "Mozambique", "Tanzania", "Kenya",
        "Uganda", "Zimbabwe", "Malawi", "Zambia", "Ethiopia",
        "Cameroon", "Côte d'Ivoire", "Ghana", "Democratic Republic of the Congo",
        "Botswana", "Lesotho", "Eswatini", "Namibia", "Rwanda", "Senegal"
    ],
    "South & South-East Asia": [
        "India", "Thailand", "Indonesia", "Myanmar", "Vietnam",
        "Cambodia", "Nepal", "Philippines", "Pakistan", "Bangladesh"
    ],
    "Eastern Europe & Central Asia": [
        "Russia", "Ukraine", "Uzbekistan", "Kazakhstan", "Tajikistan",
        "Belarus", "Moldova", "Georgia", "Kyrgyzstan", "Azerbaijan"
    ],
    "Latin America & Caribbean": [
        "Brazil", "Mexico", "Colombia", "Haiti", "Dominican Republic",
        "Guatemala", "Honduras", "Argentina", "Peru", "Jamaica"
    ],
    "Western & Central Europe": [
        "France", "United Kingdom", "Spain", "Italy", "Germany",
        "Portugal", "Netherlands", "Belgium", "Switzerland", "Sweden"
    ],
    "North America": [
        "United States", "Canada"
    ],
    "Middle East & North Africa": [
        "Iran", "Morocco", "Egypt", "Tunisia", "Sudan",
        "Somalia", "Djibouti", "Lebanon", "Algeria", "Libya"
    ],
    "East Asia & Pacific": [
        "China", "Japan", "Australia", "Papua New Guinea", "Malaysia",
        "South Korea", "New Zealand", "Mongolia", "Fiji", "Lao PDR"
    ]
}

def get_region(country: str) -> str:
    """Return the UNAIDS region for a given country."""
    for region, countries in REGIONS.items():
        if country in countries:
            return region
    return "Other"

# === Country ISO Codes (for choropleth maps) ===
COUNTRY_ISO = {
    "South Africa": "ZAF", "Nigeria": "NGA", "Mozambique": "MOZ",
    "Tanzania": "TZA", "Kenya": "KEN", "Uganda": "UGA",
    "Zimbabwe": "ZWE", "Malawi": "MWI", "Zambia": "ZMB",
    "Ethiopia": "ETH", "Cameroon": "CMR", "Côte d'Ivoire": "CIV",
    "Ghana": "GHA", "Democratic Republic of the Congo": "COD",
    "Botswana": "BWA", "Lesotho": "LSO", "Eswatini": "SWZ",
    "Namibia": "NAM", "Rwanda": "RWA", "Senegal": "SEN",
    "India": "IND", "Thailand": "THA", "Indonesia": "IDN",
    "Myanmar": "MMR", "Vietnam": "VNM", "Cambodia": "KHM",
    "Nepal": "NPL", "Philippines": "PHL", "Pakistan": "PAK",
    "Bangladesh": "BGD", "Russia": "RUS", "Ukraine": "UKR",
    "Uzbekistan": "UZB", "Kazakhstan": "KAZ", "Tajikistan": "TJK",
    "Belarus": "BLR", "Moldova": "MDA", "Georgia": "GEO",
    "Kyrgyzstan": "KGZ", "Azerbaijan": "AZE", "Brazil": "BRA",
    "Mexico": "MEX", "Colombia": "COL", "Haiti": "HTI",
    "Dominican Republic": "DOM", "Guatemala": "GTM", "Honduras": "HND",
    "Argentina": "ARG", "Peru": "PER", "Jamaica": "JAM",
    "France": "FRA", "United Kingdom": "GBR", "Spain": "ESP",
    "Italy": "ITA", "Germany": "DEU", "Portugal": "PRT",
    "Netherlands": "NLD", "Belgium": "BEL", "Switzerland": "CHE",
    "Sweden": "SWE", "United States": "USA", "Canada": "CAN",
    "Iran": "IRN", "Morocco": "MAR", "Egypt": "EGY",
    "Tunisia": "TUN", "Sudan": "SDN", "Somalia": "SOM",
    "Djibouti": "DJI", "Lebanon": "LBN", "Algeria": "DZA",
    "Libya": "LBY", "China": "CHN", "Japan": "JPN",
    "Australia": "AUS", "Papua New Guinea": "PNG", "Malaysia": "MYS",
    "South Korea": "KOR", "New Zealand": "NZL", "Mongolia": "MNG",
    "Fiji": "FJI", "Lao PDR": "LAO"
}

def save_json(data, filename: str, output_dir: str = None):
    """Save data as JSON for dashboard consumption."""
    if output_dir is None:
        output_dir = OUTPUT_DIR
    ensure_dirs()
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2, default=str)
    log(f"Saved: {filepath}")

def save_csv(df: pd.DataFrame, filename: str, output_dir: str = None):
    """Save DataFrame as CSV."""
    if output_dir is None:
        output_dir = DATA_PROCESSED
    ensure_dirs()
    filepath = os.path.join(output_dir, filename)
    df.to_csv(filepath, index=False)
    log(f"Saved: {filepath} ({len(df)} rows)")
