# Data Dictionary

## global_trends_clean.csv

| Field | Type | Description |
|-------|------|-------------|
| year | int | Calendar year (2000–2024) |
| plhiv | int | Estimated number of people living with HIV globally |
| new_infections | int | Estimated new HIV infections in that year |
| aids_deaths | int | Estimated AIDS-related deaths |
| art_coverage_pct | float | % of PLHIV receiving antiretroviral therapy |
| art_on_treatment | int | Absolute number of people on ART |
| incidence_rate_per_1000 | float | New infections per 1,000 PLHIV |
| mortality_rate_per_1000 | float | Deaths per 1,000 PLHIV |
| infection_to_death_ratio | float | Ratio of new infections to deaths |
| new_infections_yoy_pct | float | Year-over-year change in new infections (%) |
| deaths_yoy_pct | float | Year-over-year change in deaths (%) |

## country_data_clean.csv

| Field | Type | Description |
|-------|------|-------------|
| country | str | Country name |
| iso_code | str | ISO 3166-1 alpha-3 country code |
| region | str | UNAIDS region classification |
| population_millions | float | Total population (millions) |
| prevalence_pct | float | HIV prevalence among adults 15–49 (%) |
| plhiv_estimate | int | Estimated PLHIV in country |
| new_infections_2023 | int | Estimated new infections in 2023 |
| aids_deaths_2023 | int | Estimated AIDS deaths in 2023 |
| art_coverage_pct | float | ART coverage (%) |
| know_status_pct | float | % of PLHIV who know their status (1st 95) |
| viral_suppression_pct | float | % achieving viral suppression (3rd 95) |
| treatment_gap | int | Number of PLHIV not on ART |
| burden_tier | str | Classification by prevalence level |

## treatment_cascade_clean.csv

| Field | Type | Description |
|-------|------|-------------|
| region | str | UNAIDS region |
| year | int | Calendar year (2015–2024) |
| know_status_pct | float | % who know their HIV status |
| on_treatment_pct | float | % of diagnosed who are on ART |
| viral_suppression_pct | float | % on ART who achieve viral suppression |

## demographics_age_clean.csv

| Field | Type | Description |
|-------|------|-------------|
| age_group | str | Age band (0-14, 15-24, 25-34, 35-44, 45-54, 55+) |
| total_plhiv | int | Total PLHIV in age group |
| female_plhiv | int | Female PLHIV |
| male_plhiv | int | Male PLHIV |
| female_pct | float | Female share (%) |
| gender_ratio | float | Female-to-male ratio |

## demographics_key_populations_clean.csv

| Field | Type | Description |
|-------|------|-------------|
| population | str | Key population group name |
| share_new_infections | int | % of new infections attributable to group |
| estimated_size_global | float | Estimated global population size |
| prevalence_pct | float | HIV prevalence within the group (%) |
