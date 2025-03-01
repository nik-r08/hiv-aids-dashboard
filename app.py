import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import os

# ============================================================
# Page Config
# ============================================================
st.set_page_config(
    page_title="HIV/AIDS Global Dashboard",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# Custom CSS
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #C62828;
        margin-bottom: 0;
        line-height: 1.2;
    }
    .sub-header {
        font-size: 1rem;
        color: #78909C;
        margin-top: 0;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #FAFAFA 0%, #F5F5F5 100%);
        border-left: 4px solid #C62828;
        border-radius: 8px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 0.5rem;
    }
    .metric-card h3 {
        font-size: 0.8rem;
        color: #78909C;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin: 0 0 0.3rem 0;
    }
    .metric-card .value {
        font-size: 2rem;
        font-weight: 700;
        color: #212121;
        margin: 0;
    }
    .metric-card .delta {
        font-size: 0.85rem;
        margin: 0.2rem 0 0 0;
    }
    .delta-down { color: #2E7D32; }
    .delta-up { color: #C62828; }
    .section-divider {
        border: none;
        height: 1px;
        background: linear-gradient(to right, #C62828, transparent);
        margin: 2rem 0;
    }
    div[data-testid="stSidebar"] {
        background: #1A1A2E;
    }
    div[data-testid="stSidebar"] * {
        color: #E0E0E0 !important;
    }
    .insight-box {
        background: #E3F2FD;
        border-left: 4px solid #1565C0;
        border-radius: 4px;
        padding: 1rem;
        margin: 1rem 0;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# Data Loading
# ============================================================
@st.cache_data
def load_data():
    base = os.path.dirname(os.path.abspath(__file__))
    processed = os.path.join(base, "data", "processed")
    dashboard_data = os.path.join(base, "dashboard", "data")

    data = {}

    # Global trends
    data["global"] = pd.read_csv(os.path.join(processed, "global_trends_clean.csv"))

    # Country data
    data["countries"] = pd.read_csv(os.path.join(processed, "country_data_clean.csv"))

    # Regional trends
    data["regional"] = pd.read_csv(os.path.join(processed, "regional_trends_clean.csv"))

    # Treatment cascade
    data["cascade"] = pd.read_csv(os.path.join(processed, "treatment_cascade_clean.csv"))

    # Demographics
    data["age"] = pd.read_csv(os.path.join(processed, "demographics_age_clean.csv"))
    data["gender"] = pd.read_csv(os.path.join(processed, "demographics_gender_clean.csv"))
    data["key_pops"] = pd.read_csv(os.path.join(processed, "demographics_key_populations_clean.csv"))

    # Summary stats
    with open(os.path.join(processed, "summary_stats.json")) as f:
        data["summary"] = json.load(f)

    return data

data = load_data()

# ============================================================
# Color Palette
# ============================================================
COLORS = {
    "primary": "#C62828",
    "secondary": "#1565C0",
    "accent": "#FF8F00",
    "success": "#2E7D32",
    "muted": "#546E7A",
    "female": "#E91E63",
    "male": "#1976D2",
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

# ============================================================
# Sidebar
# ============================================================
with st.sidebar:
    st.markdown("## 🔬 HIV/AIDS Dashboard")
    st.markdown("---")

    page = st.radio(
        "Navigate",
        ["🏠 Overview", "📈 Global Trends", "🗺️ Geographic View",
         "💊 Treatment Cascade", "👥 Demographics", "📊 Country Rankings"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("##### Data Sources")
    st.markdown(
        """
        <small>
        • WHO Global Health Observatory<br>
        • UNAIDS AIDSinfo 2024<br>
        • CDC HIV Surveillance<br>
        • World Bank Indicators
        </small>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown(
        "<small style='color:#78909C'>Data calibrated to UNAIDS 2024 Global AIDS Update</small>",
        unsafe_allow_html=True,
    )

# ============================================================
# Helper functions
# ============================================================
def format_number(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    elif n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)

def metric_card(title, value, delta=None, delta_dir="down"):
    delta_html = ""
    if delta:
        css = "delta-down" if delta_dir == "down" else "delta-up"
        arrow = "↓" if delta_dir == "down" else "↑"
        delta_html = f'<p class="delta {css}">{arrow} {delta}</p>'
    return f"""
    <div class="metric-card">
        <h3>{title}</h3>
        <p class="value">{value}</p>
        {delta_html}
    </div>
    """

def plotly_defaults(fig, height=450):
    fig.update_layout(
        template="plotly_white",
        height=height,
        font=dict(family="DM Sans, sans-serif"),
        margin=dict(l=40, r=20, t=50, b=40),
        hovermode="x unified",
    )
    return fig

# ============================================================
# PAGE: Overview
# ============================================================
if page == "🏠 Overview":
    st.markdown('<p class="main-header">HIV/AIDS Global Epidemiological Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Comprehensive analysis of the global HIV epidemic using WHO, UNAIDS, and CDC data (2000–2024)</p>', unsafe_allow_html=True)

    summary = data["summary"]

    # Top metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(metric_card(
            "People Living with HIV",
            format_number(summary["current_plhiv"]),
            "2024 estimate",
        ), unsafe_allow_html=True)
    with c2:
        st.markdown(metric_card(
            "New Infections",
            format_number(summary["current_new_infections"]),
            f"{summary['infection_decline_since_2000_pct']}% decline since 2000",
            "down",
        ), unsafe_allow_html=True)
    with c3:
        st.markdown(metric_card(
            "AIDS-Related Deaths",
            format_number(summary["current_deaths"]),
            f"{summary['death_decline_since_peak_pct']}% decline from {summary['peak_deaths_year']} peak",
            "down",
        ), unsafe_allow_html=True)
    with c4:
        st.markdown(metric_card(
            "ART Coverage",
            f"{summary['current_art_coverage']}%",
            "~31.6M people on treatment",
        ), unsafe_allow_html=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Overview chart
    df = data["global"]

    col1, col2 = st.columns([3, 2])

    with col1:
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Scatter(
            x=df["year"], y=df["plhiv"] / 1e6,
            name="People Living with HIV",
            fill="tozeroy", fillcolor="rgba(198,40,40,0.1)",
            line=dict(color=COLORS["primary"], width=3),
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            x=df["year"], y=df["new_infections"] / 1e6,
            name="New Infections",
            line=dict(color=COLORS["secondary"], width=2.5),
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            x=df["year"], y=df["aids_deaths"] / 1e6,
            name="AIDS Deaths",
            line=dict(color=COLORS["muted"], width=2, dash="dot"),
        ), secondary_y=False)
        fig.add_trace(go.Scatter(
            x=df["year"], y=df["art_coverage_pct"],
            name="ART Coverage (%)",
            line=dict(color=COLORS["success"], width=2.5),
        ), secondary_y=True)

        fig.update_yaxes(title_text="Millions", secondary_y=False)
        fig.update_yaxes(title_text="ART Coverage (%)", range=[0, 100], secondary_y=True)
        fig.update_layout(title="Global HIV/AIDS Trends (2000–2024)", legend=dict(orientation="h", y=-0.15))
        fig = plotly_defaults(fig, 420)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Key Insights")
        st.markdown("""
        <div class="insight-box">
            <strong>Infections declining:</strong> New HIV infections have fallen ~59% since their peak,
            but 1.3M new cases per year remains far from the 2030 elimination target.
        </div>
        <div class="insight-box">
            <strong>Treatment revolution:</strong> ART coverage grew from under 2% to nearly 78%
            in two decades — one of the greatest public health achievements in history.
        </div>
        <div class="insight-box">
            <strong>Mortality halved:</strong> AIDS deaths peaked at ~1.8M in 2004 and have since
            declined by 65%, directly linked to treatment expansion.
        </div>
        """, unsafe_allow_html=True)

# ============================================================
# PAGE: Global Trends
# ============================================================
elif page == "📈 Global Trends":
    st.markdown('<p class="main-header">Global Trends</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">25-year trajectory of the HIV epidemic</p>', unsafe_allow_html=True)

    df = data["global"]

    # Infections vs Deaths
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["year"], y=df["new_infections"] / 1e6,
        name="New Infections", fill="tozeroy",
        fillcolor="rgba(21,101,192,0.12)",
        line=dict(color=COLORS["secondary"], width=3),
    ))
    fig.add_trace(go.Scatter(
        x=df["year"], y=df["aids_deaths"] / 1e6,
        name="AIDS-Related Deaths", fill="tozeroy",
        fillcolor="rgba(84,110,122,0.08)",
        line=dict(color=COLORS["muted"], width=2.5),
    ))
    fig.update_layout(title="New Infections vs AIDS-Related Deaths (Millions)")
    fig = plotly_defaults(fig, 380)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # ART Coverage
    colors = ["#2E7D32" if v >= 75 else "#66BB6A" if v >= 50 else "#A5D6A7" for v in df["art_coverage_pct"]]
    fig2 = go.Figure(go.Bar(
        x=df["year"], y=df["art_coverage_pct"],
        marker_color=colors,
    ))
    fig2.update_layout(title="ART Coverage Expansion (%)", yaxis_range=[0, 100])
    fig2 = plotly_defaults(fig2, 350)
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Regional breakdown
    df_reg = data["regional"]
    fig3 = px.area(
        df_reg, x="year", y="plhiv", color="region",
        color_discrete_map=REGION_COLORS,
        title="People Living with HIV by Region",
    )
    fig3.update_layout(legend=dict(orientation="h", y=-0.2))
    fig3 = plotly_defaults(fig3, 450)
    st.plotly_chart(fig3, use_container_width=True)

# ============================================================
# PAGE: Geographic View
# ============================================================
elif page == "🗺️ Geographic View":
    st.markdown('<p class="main-header">Geographic Distribution</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">HIV prevalence across countries and regions</p>', unsafe_allow_html=True)

    df = data["countries"]

    metric = st.selectbox("Select metric:", [
        "Prevalence Rate (%)", "People Living with HIV",
        "ART Coverage (%)", "Treatment Gap"
    ])

    col_map = {
        "Prevalence Rate (%)": "prevalence_pct",
        "People Living with HIV": "plhiv_estimate",
        "ART Coverage (%)": "art_coverage_pct",
        "Treatment Gap": "treatment_gap",
    }

    chosen = col_map[metric]

    fig = px.choropleth(
        df, locations="iso_code", color=chosen,
        hover_name="country",
        hover_data={
            "prevalence_pct": ":.1f",
            "plhiv_estimate": ":,.0f",
            "art_coverage_pct": ":.1f",
            "iso_code": False,
        },
        color_continuous_scale="OrRd" if chosen != "art_coverage_pct" else "Greens",
        title=f"{metric} by Country",
    )
    fig.update_layout(
        geo=dict(showframe=False, projection_type="natural earth"),
        height=550,
        margin=dict(l=0, r=0, t=50, b=0),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Regional bar comparison
    reg_agg = df.groupby("region").agg(
        total_plhiv=("plhiv_estimate", "sum"),
        avg_prevalence=("prevalence_pct", "mean"),
        avg_art=("art_coverage_pct", "mean"),
        n_countries=("country", "count"),
    ).reset_index().sort_values("total_plhiv", ascending=True)

    fig2 = px.bar(
        reg_agg, y="region", x="total_plhiv",
        color="region", color_discrete_map=REGION_COLORS,
        orientation="h", title="Total PLHIV by Region",
    )
    fig2.update_layout(showlegend=False, yaxis_title="")
    fig2 = plotly_defaults(fig2, 400)
    st.plotly_chart(fig2, use_container_width=True)

# ============================================================
# PAGE: Treatment Cascade
# ============================================================
elif page == "💊 Treatment Cascade":
    st.markdown('<p class="main-header">Treatment Cascade</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Progress toward UNAIDS 95-95-95 targets by region</p>', unsafe_allow_html=True)

    df = data["cascade"]

    st.markdown("""
    <div class="insight-box">
        <strong>95-95-95 Targets:</strong> By 2025, 95% of PLHIV should know their status,
        95% of those diagnosed should be on treatment, and 95% on treatment should achieve viral suppression.
    </div>
    """, unsafe_allow_html=True)

    # Year selector
    years = sorted(df["year"].unique())
    selected_year = st.select_slider("Select year:", options=years, value=years[-1])

    df_year = df[df["year"] == selected_year]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Know Status", x=df_year["region"], y=df_year["know_status_pct"],
        marker_color=COLORS["secondary"],
    ))
    fig.add_trace(go.Bar(
        name="On Treatment", x=df_year["region"], y=df_year["on_treatment_pct"],
        marker_color=COLORS["accent"],
    ))
    fig.add_trace(go.Bar(
        name="Virally Suppressed", x=df_year["region"], y=df_year["viral_suppression_pct"],
        marker_color=COLORS["success"],
    ))
    fig.add_hline(y=95, line_dash="dash", line_color="red",
                  annotation_text="95% Target", annotation_position="top right")

    fig.update_layout(
        barmode="group", title=f"Treatment Cascade by Region ({selected_year})",
        yaxis_range=[0, 105], yaxis_title="Percentage (%)",
        legend=dict(orientation="h", y=-0.25),
        xaxis_tickangle=-30,
    )
    fig = plotly_defaults(fig, 500)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Gap analysis
    st.markdown("#### Gap Analysis (distance to 95% target)")
    df_gap = df_year.copy()
    df_gap["gap_1st"] = (95 - df_gap["know_status_pct"]).clip(lower=0)
    df_gap["gap_2nd"] = (95 - df_gap["on_treatment_pct"]).clip(lower=0)
    df_gap["gap_3rd"] = (95 - df_gap["viral_suppression_pct"]).clip(lower=0)

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(name="Diagnosis gap", x=df_gap["region"], y=df_gap["gap_1st"], marker_color="#EF5350"))
    fig2.add_trace(go.Bar(name="Treatment gap", x=df_gap["region"], y=df_gap["gap_2nd"], marker_color="#FF7043"))
    fig2.add_trace(go.Bar(name="Suppression gap", x=df_gap["region"], y=df_gap["gap_3rd"], marker_color="#FFA726"))
    fig2.update_layout(barmode="stack", title="Cumulative Gap to 95-95-95", yaxis_title="Percentage points", xaxis_tickangle=-30)
    fig2 = plotly_defaults(fig2, 400)
    st.plotly_chart(fig2, use_container_width=True)

# ============================================================
# PAGE: Demographics
# ============================================================
elif page == "👥 Demographics":
    st.markdown('<p class="main-header">Demographics</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Age, gender, and key population breakdowns</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        # Age/gender pyramid
        df_age = data["age"]
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=df_age["age_group"], x=-df_age["male_plhiv"] / 1e6,
            name="Male", orientation="h",
            marker_color=COLORS["male"],
        ))
        fig.add_trace(go.Bar(
            y=df_age["age_group"], x=df_age["female_plhiv"] / 1e6,
            name="Female", orientation="h",
            marker_color=COLORS["female"],
        ))
        fig.update_layout(
            barmode="overlay",
            title="Population Pyramid by Age & Gender",
            xaxis=dict(title="Millions", tickvals=[-6, -4, -2, 0, 2, 4, 6],
                       ticktext=["6", "4", "2", "0", "2", "4", "6"]),
            legend=dict(orientation="h", y=-0.15),
        )
        fig = plotly_defaults(fig, 420)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Key populations
        df_kp = data["key_pops"].dropna(subset=["prevalence_pct"])
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=df_kp["share_new_infections"],
            y=df_kp["population"],
            orientation="h",
            marker_color=["#534AB7", "#0F6E56", "#D85A30", "#D4537E", "#546E7A"],
            text=df_kp["share_new_infections"].apply(lambda x: f"{x}%"),
            textposition="outside",
        ))
        fig2.update_layout(
            title="Share of New Infections by Key Population",
            xaxis_title="Percentage of new infections (%)",
            yaxis=dict(autorange="reversed"),
        )
        fig2 = plotly_defaults(fig2, 420)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Gender trends over time
    df_gen = data["gender"]
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=df_gen["year"], y=df_gen["female_plhiv"] / 1e6,
        name="Female", fill="tonexty",
        line=dict(color=COLORS["female"], width=2.5),
    ))
    fig3.add_trace(go.Scatter(
        x=df_gen["year"], y=df_gen["male_plhiv"] / 1e6,
        name="Male", fill="tozeroy",
        line=dict(color=COLORS["male"], width=2.5),
    ))
    fig3.update_layout(title="PLHIV by Gender Over Time", yaxis_title="Millions", legend=dict(orientation="h", y=-0.15))
    fig3 = plotly_defaults(fig3, 380)
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("""
    <div class="insight-box">
        <strong>Gender disparity:</strong> Women represent ~52% of all PLHIV globally.
        Among young people (15–24) in Sub-Saharan Africa, young women are 3x more likely to acquire HIV than young men.
    </div>
    """, unsafe_allow_html=True)

# ============================================================
# PAGE: Country Rankings
# ============================================================
elif page == "📊 Country Rankings":
    st.markdown('<p class="main-header">Country Rankings</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Sortable country-level HIV indicators</p>', unsafe_allow_html=True)

    df = data["countries"].copy()

    # Filters
    col1, col2 = st.columns(2)
    with col1:
        regions = st.multiselect(
            "Filter by region:",
            options=sorted(df["region"].unique()),
            default=sorted(df["region"].unique()),
        )
    with col2:
        sort_by = st.selectbox("Sort by:", [
            "prevalence_pct", "plhiv_estimate", "art_coverage_pct",
            "treatment_gap", "know_status_pct", "viral_suppression_pct",
        ], format_func=lambda x: x.replace("_", " ").title())

    df_filtered = df[df["region"].isin(regions)].sort_values(sort_by, ascending=False)

    # Top 10 bar chart
    top10 = df_filtered.head(10)
    fig = px.bar(
        top10, x=sort_by, y="country",
        color="region", color_discrete_map=REGION_COLORS,
        orientation="h", title=f"Top 10 Countries by {sort_by.replace('_', ' ').title()}",
    )
    fig.update_layout(yaxis=dict(autorange="reversed"), xaxis_title="", yaxis_title="")
    fig = plotly_defaults(fig, 400)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # Full table
    st.markdown("#### Full Country Data")
    display_cols = [
        "country", "region", "prevalence_pct", "plhiv_estimate",
        "art_coverage_pct", "know_status_pct", "viral_suppression_pct", "treatment_gap",
    ]
    st.dataframe(
        df_filtered[display_cols].reset_index(drop=True),
        column_config={
            "country": "Country",
            "region": "Region",
            "prevalence_pct": st.column_config.NumberColumn("Prevalence (%)", format="%.1f"),
            "plhiv_estimate": st.column_config.NumberColumn("PLHIV", format="%d"),
            "art_coverage_pct": st.column_config.NumberColumn("ART Coverage (%)", format="%.1f"),
            "know_status_pct": st.column_config.NumberColumn("Know Status (%)", format="%.1f"),
            "viral_suppression_pct": st.column_config.NumberColumn("Viral Suppression (%)", format="%.1f"),
            "treatment_gap": st.column_config.NumberColumn("Treatment Gap", format="%d"),
        },
        use_container_width=True,
        height=500,
    )

# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#78909C; font-size:0.85rem;'>"
    "Data sources: UNAIDS Global AIDS Update 2024 · WHO Global Health Observatory · CDC HIV Surveillance<br>"
    "Built with Python, Streamlit, and Plotly · "
    "<a href='https://github.com/nik-r08/hiv-aids-dashboard'>GitHub Repository</a>"
    "</p>",
    unsafe_allow_html=True,
)
