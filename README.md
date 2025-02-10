# 🔬 HIV/AIDS Global Epidemiological Dashboard

**A comprehensive data analysis and interactive visualization platform for HIV/AIDS prevalence trends, demographics, and geographic distribution.**

Built as a portfolio project demonstrating healthcare data analytics capabilities, with relevance to organizations like [amfAR](https://www.amfar.org/) — The Foundation for AIDS Research.

---

## 📊 Project Overview

This project analyzes publicly available HIV/AIDS epidemiological data from sources including WHO, UNAIDS, and CDC to produce an interactive dashboard that visualizes:

- **Global Prevalence Trends** — HIV infection rates over time (2000–2024)
- **Demographic Breakdown** — Infection rates by age group, gender, and key populations
- **Geographic Distribution** — Country/region-level choropleth and comparison views
- **Treatment Cascade** — Progress toward UNAIDS 95-95-95 targets
- **New Infections & Mortality** — Year-over-year changes and trend analysis

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Data Processing | Python 3.11+, pandas, NumPy |
| Visualization | Plotly, Plotly Express |
| Dashboard | React.js (interactive frontend) |
| Data Sources | WHO GHO API, UNAIDS AIDSinfo, CDC ATLAS |
| Version Control | Git + GitHub |
| Deployment | GitHub Pages / Vercel |

## 📁 Project Structure

```
hiv-dashboard/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/                    # Original downloaded datasets
│   ├── processed/              # Cleaned & transformed data
│   └── data_dictionary.md      # Field descriptions
├── scripts/
│   ├── 01_data_collection.py   # API fetching & download
│   ├── 02_data_cleaning.py     # Cleaning & preprocessing
│   ├── 03_analysis.py          # Statistical analysis
│   ├── 04_visualizations.py    # Generate Plotly charts
│   └── utils.py                # Shared helper functions
├── dashboard/
│   └── index.html              # Interactive dashboard (standalone)
├── notebooks/
│   └── exploration.ipynb       # Exploratory data analysis
├── docs/
│   ├── methodology.md          # Data processing methodology
│   └── findings.md             # Key findings summary
└── assets/
    └── screenshots/            # Dashboard screenshots for README
```

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/hiv-aids-dashboard.git
cd hiv-aids-dashboard

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run the Data Pipeline

```bash
# Step 1: Collect data from public APIs
python scripts/01_data_collection.py

# Step 2: Clean and preprocess
python scripts/02_data_cleaning.py

# Step 3: Run analysis
python scripts/03_analysis.py

# Step 4: Generate visualizations
python scripts/04_visualizations.py
```

### View the Dashboard

Open `dashboard/index.html` in your browser, or serve locally:

```bash
python -m http.server 8000 --directory dashboard
```

## 📈 Key Findings

- Global new HIV infections have declined ~XX% since 2010
- Sub-Saharan Africa continues to bear the highest burden (~XX% of global cases)
- Treatment access has expanded significantly, with XX countries meeting 95-95-95 targets
- Key populations (MSM, PWID, sex workers) remain disproportionately affected
- Gender disparities persist, particularly among young women in sub-Saharan Africa

## 🎯 UNAIDS 95-95-95 Targets

The dashboard tracks progress toward the UNAIDS Fast-Track targets:
- **95%** of people living with HIV know their status
- **95%** of people who know their status are on treatment
- **95%** of people on treatment have suppressed viral loads

## 📚 Data Sources

| Source | Description | URL |
|--------|-------------|-----|
| WHO GHO | Global Health Observatory indicators | https://www.who.int/data/gho |
| UNAIDS | AIDSinfo country factsheets | https://aidsinfo.unaids.org/ |
| CDC | HIV Surveillance Reports | https://www.cdc.gov/hiv/data-research/ |
| World Bank | Population & development indicators | https://data.worldbank.org/ |

## 🤝 Relevance to amfAR

This project demonstrates:
- Deep understanding of HIV/AIDS epidemiology and public health metrics
- Ability to work with complex, multi-source healthcare datasets
- Data storytelling skills relevant to research communication
- Technical proficiency in modern data analysis tools

## 📄 License

This project uses publicly available data. Analysis and code are MIT licensed.

---

*Built with ❤️ for public health data transparency*
