# U.S. Labor Statistics Dashboard
## Government Employment Trends & Workforce Planning

- **Author:** Scott Else
- **University:** University of Nebraska at Omaha
- **Course:** ECON 8320 - Tools for Data Analysis
- **Instructor:** Dr. Dustin White
- **Dashboard Version:** 1.1

## Live Interactive Dashboard

[Launch the U.S. Labor Statistics Dashboard](https://econ8320-bls-dashboard.streamlit.app)

The dashboard is publicly accessible through Streamlit Community Cloud.
No local installation is required to view or interact with the dashboard.

## Project Overview

This project uses publicly available Bureau of Labor Statistics
(BLS) data to examine national labor market conditions and
employment trends across federal, state, and local government.

The interactive dashboard supports evidence-driven public-sector
workforce planning and demonstrates data collection, cleaning,
validation, visualization, and reproducible analysis using Python.

## Research Question

How have federal, state, and local government employment trends
changed relative to overall U.S. nonfarm employment since
January 2024, and what implications do these trends have for
public-sector workforce planning?

## Data Sources

Data are collected through the BLS Public Data API.

All seven series are national, monthly, and seasonally adjusted.

| BLS Series ID | Description | Unit |
|---|---|---|
| CES0000000001 | Total nonfarm employment | Thousands of jobs |
| LNS14000000 | Unemployment rate | Percent |
| LNS11300000 | Labor force participation rate | Percent |
| CES9000000001 | Total government employment | Thousands of jobs |
| CES9091000001 | Federal government employment | Thousands of jobs |
| CES9092000001 | State government employment | Thousands of jobs |
| CES9093000001 | Local government employment | Thousands of jobs |

Official BLS resources:

- Public Data API: https://www.bls.gov/developers/
- Current Employment Statistics: https://www.bls.gov/ces/
- Current Population Survey: https://www.bls.gov/cps/
- Employment Situation: https://www.bls.gov/news.release/empsit.htm

## Dashboard Features

1. National Labor Market
2. Government Employment
3. Comparative Analysis
4. Workforce Planning
5. Data & Methodology

The dashboard includes interactive date filtering, employment
levels, monthly employment changes, year-over-year growth,
indexed employment trends, government employment share,
and downloadable data.

## Methodology

- Collect monthly observations beginning January 2024.
- Validate series identifiers and numerical observations.
- Check for duplicate observations and missing data.
- Preserve historical observations and incorporate BLS revisions.
- Calculate month-over-month employment changes.
- Calculate year-over-year percentage changes.
- Index employment to January 2024 = 100.
- Calculate government employment as a share of nonfarm employment.
- Preserve missing observations rather than imputing values.

The dashboard reads a locally stored CSV dataset rather than
requesting new BLS data whenever a user opens the application.

## Initial Findings

January 2024 through November 2026:

| Employment Category | Change in Jobs | Percentage Change |
|---|---:|---:|
| Total nonfarm | +2,177,000 | +1.39% |
| Total government | +177,000 | +0.76% |
| Federal government | -301,000 | -10.13% |
| State government | +96,000 | +1.78% |
| Local government | +382,000 | +2.58% |

Aggregate government employment growth masks substantially
different employment trends across levels of government.

Federal employment declined while state and local government
employment increased over the study period.

These findings support further examination of recruitment,
retention, critical skills, workload, and workforce capacity.

## Limitations

Employment counts alone cannot establish staffing adequacy,
service quality, productivity, or the causes of employment changes.

Payroll employment and household survey statistics measure
different aspects of the labor market.

BLS estimates may be revised following their initial publication.
Missing observations are not treated as zero.

The initial findings above represent the November 2026 data
snapshot and may change as additional data become available.

## Repository Structure

- app.py: Interactive Streamlit dashboard
- requirements.txt: Python dependencies
- data/bls_seven_series.csv: Cleaned BLS dataset
- scripts/collect_data.py: Data collection and validation
- scripts/bls_proof_of_concept.py: Initial API experiment

## Reproducing the Project

The project was developed and tested using Ubuntu Linux
and Python 3.14.4.

Clone the repository:

    git clone https://github.com/Scott68066-creator/econ8320-bls-dashboard.git
    cd econ8320-bls-dashboard

Create and activate a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

Refresh the BLS dataset:

    python scripts/collect_data.py

Launch the dashboard:

    python -m streamlit run app.py

## Automated Data Collection

GitHub Actions is configured to automatically execute the data
collection script on the 15th of each month at 15:00 UTC.

The workflow:

- Retrieves current and historical BLS observations.
- Validates and cleans all seven data series.
- Updates the CSV dataset.
- Commits and pushes the dataset when changes are detected.
- Avoids unnecessary commits when data remain unchanged.
- Supports manual execution through GitHub Actions.

The first manual workflow test on December 14, 2026,
completed successfully in 17 seconds.

The workflow retrieved and validated 243 observations covering
January 2024 through November 2026. Two unavailable household
survey observations for October 2025 were correctly identified
and preserved as missing data.

The scheduled trigger and automatic push of changed data
have not yet been exercised.

Workflow file: `.github/workflows/update_bls_data.yml`

[View GitHub Actions](https://github.com/Scott68066-creator/econ8320-bls-dashboard/actions)


## Project Purpose

This academic project demonstrates practical applications of
Python, public government data, reproducible analytics,
interactive visualization, and evidence-driven workforce planning.

