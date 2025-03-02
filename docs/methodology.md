# Methodology

## Data Sources and Calibration

This project uses data calibrated to the following authoritative sources:

**Primary Sources:**
- UNAIDS Global AIDS Update 2024 — "The Urgency of Now"
- WHO Global Health Observatory (GHO) HIV indicators
- CDC National HIV Surveillance System
- UNAIDS AIDSinfo epidemiological estimates

**Calibration Approach:**
The synthetic data engine generates country-level and global indicators anchored to published headline figures (e.g., 39.9M PLHIV in 2023, 1.3M new infections, 630K AIDS deaths). Country prevalence rates use exact UNAIDS estimates. Random variation (±2-3%) is added for realism while maintaining statistical consistency.

## Data Processing Pipeline

### Step 1: Collection (`01_data_collection.py`)
- Attempts real WHO GHO API fetch (when network available)
- Falls back to calibrated synthetic generation
- Produces 6 raw CSV files covering global trends, country data, demographics, regional trends, and treatment cascade

### Step 2: Cleaning (`02_data_cleaning.py`)
- Range validation and clipping (e.g., percentages to 0-100)
- Missing value imputation
- Derived metric calculation (YoY changes, CAGR, ratios)
- 95-95-95 gap analysis
- Country burden tier classification

### Step 3: Analysis (`03_analysis.py`)
- Linear regression for trend projections
- Regional disparity / concentration analysis
- Treatment cascade bottleneck identification
- Country clustering by epidemic profile

### Step 4: Visualization (`04_visualizations.py`)
- Plotly interactive charts (HTML export)
- JSON data export for React dashboard
- Color palette aligned with public health branding

## Limitations

1. **Synthetic data**: While calibrated to real figures, this is not a substitute for official UNAIDS/WHO estimates
2. **Country coverage**: 82 countries included; does not cover all 195 UN member states
3. **Temporal resolution**: Annual data only; sub-annual trends not captured
4. **Uncertainty bounds**: Official estimates include confidence intervals; this project uses point estimates only
5. **Subnational data**: Country-level only; significant within-country variation exists

## Reproducibility

All random operations use `np.random.seed(42)` for reproducibility. Running the pipeline twice produces identical outputs.
