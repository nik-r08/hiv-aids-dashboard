"""
04_visualizations.py — Generate Plotly visualizations and export for dashboard.

Produces:
  - Interactive HTML charts (standalone)
  - JSON data files for the React dashboard
  - Static PNG exports for documentation

Run: python scripts/04_visualizations.py
"""

import os
import sys
import json
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

sys.path.insert(0, os.path.dirname(__file__))
from utils import ensure_dirs, log, DATA_PROCESSED, OUTPUT_DIR, save_json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIZ_DIR = os.path.join(PROJECT_ROOT, "dashboard", "charts")
JSON_DIR = os.path.join(PROJECT_ROOT, "dashboard", "data")

# Public health dashboard color palette
COLORS = {
    "primary": "#C62828",      # Primary red
    "secondary": "#1565C0",    # Deep blue
    "accent": "#FF8F00",       # Amber
    "success": "#2E7D32",      # Green
    "muted": "#546E7A",        # Blue grey
    "female": "#E91E63",       # Pink
    "male": "#1976D2",         # Blue
    "bg": "#FAFAFA",
}

REGION_COLORS = {
    "Sub-Saharan Africa": "#C62828",
    "South & South-East Asia": "#E65100",
    "Eastern Europe & Central Asia": "#4527A0",
    "Latin America & Caribbean": "#2E7D32",
    "Western & Central Europe": "#1565C0",
    "North America": "#00838F",
    "Middle East & North Africa": "#FF8F00",
    "East Asia & Pacific": "#6A1B9A",
}


def create_global_trends_chart():
    """Multi-line chart: PLHIV, new infections, deaths over time."""
    log("Creating global trends chart...")
    df = pd.read_csv(os.path.join(DATA_PROCESSED, "global_trends_clean.csv"))

    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        row_heights=[0.6, 0.4],
        subplot_titles=("People Living with HIV (millions)", "New Infections & Deaths (millions)")
    )

    # PLHIV
    fig.add_trace(go.Scatter(
        x=df["year"], y=df["plhiv"] / 1e6,
        name="People Living with HIV",
        fill="tozeroy", fillcolor="rgba(198,40,40,0.15)",
        line=dict(color=COLORS["primary"], width=3),
    ), row=1, col=1)

    # New infections
    fig.add_trace(go.Scatter(
        x=df["year"], y=df["new_infections"] / 1e6,
        name="New Infections",
        line=dict(color=COLORS["secondary"], width=2.5),
    ), row=2, col=1)

    # Deaths
    fig.add_trace(go.Scatter(
        x=df["year"], y=df["aids_deaths"] / 1e6,
        name="AIDS-Related Deaths",
        line=dict(color=COLORS["muted"], width=2.5, dash="dot"),
    ), row=2, col=1)

    fig.update_layout(
        height=600, template="plotly_white",
        title="Global HIV/AIDS Trends (2000–2024)",
        hovermode="x unified",
        font=dict(family="Helvetica Neue, sans-serif"),
    )

    os.makedirs(VIZ_DIR, exist_ok=True)
    fig.write_html(os.path.join(VIZ_DIR, "global_trends.html"))

    # Export JSON for dashboard
    save_json({
        "years": df["year"].tolist(),
        "plhiv": (df["plhiv"] / 1e6).round(2).tolist(),
        "new_infections": (df["new_infections"] / 1e6).round(2).tolist(),
        "deaths": (df["aids_deaths"] / 1e6).round(2).tolist(),
        "art_coverage": df["art_coverage_pct"].tolist(),
    }, "chart_global_trends.json", JSON_DIR)


def create_choropleth():
    """World choropleth map of HIV prevalence."""
    log("Creating prevalence choropleth...")
    df = pd.read_csv(os.path.join(DATA_PROCESSED, "country_data_clean.csv"))

    fig = px.choropleth(
        df,
        locations="iso_code",
        color="prevalence_pct",
        hover_name="country",
        hover_data={
            "prevalence_pct": ":.1f",
            "plhiv_estimate": ":,.0f",
            "art_coverage_pct": ":.1f",
            "iso_code": False,
        },
        color_continuous_scale=[
            [0, "#FFF3E0"],
            [0.05, "#FFE0B2"],
            [0.1, "#FFB74D"],
            [0.2, "#FF9800"],
            [0.4, "#E65100"],
            [0.7, "#C62828"],
            [1, "#4A0000"],
        ],
        labels={"prevalence_pct": "HIV Prevalence (%)"},
    )

    fig.update_layout(
        title="HIV Prevalence Rate by Country (% of adults 15–49)",
        template="plotly_white",
        height=500,
        geo=dict(showframe=False, projection_type="natural earth"),
        font=dict(family="Helvetica Neue, sans-serif"),
    )

    fig.write_html(os.path.join(VIZ_DIR, "choropleth.html"))

    save_json(
        df[["country", "iso_code", "prevalence_pct", "plhiv_estimate",
            "art_coverage_pct", "region"]].to_dict(orient="records"),
        "chart_choropleth.json", JSON_DIR
    )


def create_regional_comparison():
    """Stacked area chart of PLHIV by region."""
    log("Creating regional comparison chart...")
    df = pd.read_csv(os.path.join(DATA_PROCESSED, "regional_trends_clean.csv"))

    fig = px.area(
        df, x="year", y="plhiv", color="region",
        color_discrete_map=REGION_COLORS,
        labels={"plhiv": "People Living with HIV", "year": "Year"},
    )

    fig.update_layout(
        title="People Living with HIV by Region (2000–2024)",
        template="plotly_white",
        height=500,
        font=dict(family="Helvetica Neue, sans-serif"),
        legend=dict(orientation="h", y=-0.2),
    )

    fig.write_html(os.path.join(VIZ_DIR, "regional_comparison.html"))

    # Pivot for dashboard JSON
    pivot = df.pivot_table(index="year", columns="region", values="plhiv").reset_index()
    save_json({
        "years": pivot["year"].tolist(),
        "regions": {col: (pivot[col] / 1e6).round(2).tolist() for col in pivot.columns if col != "year"}
    }, "chart_regional_trends.json", JSON_DIR)


def create_treatment_cascade():
    """Grouped bar chart: 95-95-95 cascade by region."""
    log("Creating treatment cascade chart...")
    df = pd.read_csv(os.path.join(DATA_PROCESSED, "treatment_cascade_clean.csv"))
    latest = df[df["year"] == df["year"].max()].copy()

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Know Status", x=latest["region"],
        y=latest["know_status_pct"],
        marker_color=COLORS["secondary"],
    ))
    fig.add_trace(go.Bar(
        name="On Treatment", x=latest["region"],
        y=latest["on_treatment_pct"],
        marker_color=COLORS["accent"],
    ))
    fig.add_trace(go.Bar(
        name="Virally Suppressed", x=latest["region"],
        y=latest["viral_suppression_pct"],
        marker_color=COLORS["success"],
    ))

    # 95% target line
    fig.add_hline(y=95, line_dash="dash", line_color="red",
                  annotation_text="95% Target", annotation_position="top right")

    fig.update_layout(
        title="Treatment Cascade: Progress Toward 95-95-95 Targets",
        barmode="group", template="plotly_white", height=500,
        yaxis_title="Percentage (%)", yaxis_range=[0, 105],
        font=dict(family="Helvetica Neue, sans-serif"),
        legend=dict(orientation="h", y=-0.3),
    )

    fig.write_html(os.path.join(VIZ_DIR, "treatment_cascade.html"))

    save_json(latest[["region", "know_status_pct", "on_treatment_pct",
                       "viral_suppression_pct"]].to_dict(orient="records"),
              "chart_cascade.json", JSON_DIR)


def create_demographics_charts():
    """Age/gender distribution charts."""
    log("Creating demographics charts...")

    # Age pyramid
    df_age = pd.read_csv(os.path.join(DATA_PROCESSED, "demographics_age_clean.csv"))

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=df_age["age_group"],
        x=-df_age["male_plhiv"] / 1e6,
        name="Male", orientation="h",
        marker_color=COLORS["male"],
    ))
    fig.add_trace(go.Bar(
        y=df_age["age_group"],
        x=df_age["female_plhiv"] / 1e6,
        name="Female", orientation="h",
        marker_color=COLORS["female"],
    ))

    fig.update_layout(
        title="HIV Population Pyramid by Age and Gender",
        barmode="overlay", template="plotly_white", height=400,
        xaxis_title="Millions",
        font=dict(family="Helvetica Neue, sans-serif"),
    )

    fig.write_html(os.path.join(VIZ_DIR, "demographics_pyramid.html"))

    # Key populations pie
    df_kp = pd.read_csv(os.path.join(DATA_PROCESSED, "demographics_key_populations_clean.csv"))

    fig2 = px.pie(
        df_kp, values="share_new_infections", names="population",
        title="Share of New HIV Infections by Key Population",
        color_discrete_sequence=px.colors.qualitative.Set2,
        hole=0.4,
    )
    fig2.update_layout(
        template="plotly_white", height=400,
        font=dict(family="Helvetica Neue, sans-serif"),
    )
    fig2.write_html(os.path.join(VIZ_DIR, "key_populations.html"))

    # Export JSON
    save_json({
        "age_pyramid": df_age.to_dict(orient="records"),
        "key_populations": df_kp.to_dict(orient="records"),
    }, "chart_demographics.json", JSON_DIR)


def create_art_coverage_timeline():
    """ART coverage over time with milestone annotations."""
    log("Creating ART coverage timeline...")
    df = pd.read_csv(os.path.join(DATA_PROCESSED, "global_trends_clean.csv"))

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df["year"], y=df["art_coverage_pct"],
        fill="tozeroy", fillcolor="rgba(46,125,50,0.2)",
        line=dict(color=COLORS["success"], width=3),
        name="ART Coverage",
    ))

    # Milestone annotations
    milestones = [
        (2003, "WHO '3 by 5' Initiative"),
        (2011, "Treatment as Prevention proven"),
        (2014, "UNAIDS 90-90-90 targets set"),
        (2020, "COVID-19 disruption"),
    ]
    for yr, label in milestones:
        val = df.loc[df["year"] == yr, "art_coverage_pct"].values
        if len(val):
            fig.add_annotation(x=yr, y=val[0], text=label,
                             showarrow=True, arrowhead=2, ax=0, ay=-40)

    fig.update_layout(
        title="Antiretroviral Therapy Coverage (2000–2024)",
        yaxis_title="Coverage (%)", yaxis_range=[0, 100],
        template="plotly_white", height=450,
        font=dict(family="Helvetica Neue, sans-serif"),
    )

    fig.write_html(os.path.join(VIZ_DIR, "art_coverage.html"))


def main():
    ensure_dirs()
    os.makedirs(VIZ_DIR, exist_ok=True)
    os.makedirs(JSON_DIR, exist_ok=True)

    log("=" * 60)
    log("HIV/AIDS Visualization Generation")
    log("=" * 60)

    create_global_trends_chart()
    create_choropleth()
    create_regional_comparison()
    create_treatment_cascade()
    create_demographics_charts()
    create_art_coverage_timeline()

    log(f"\n✓ Visualizations complete!")
    log(f"  Charts: {VIZ_DIR}")
    log(f"  JSON data: {JSON_DIR}")


if __name__ == "__main__":
    main()
