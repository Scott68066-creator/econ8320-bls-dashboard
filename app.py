"""ECON 8320: National labor market and government employment dashboard."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="U.S. Labor Statistics Dashboard", layout="wide")
DATA = Path(__file__).resolve().parent / "data" / "bls_seven_series.csv"
SERIES = {
    "CES0000000001": "Nonfarm employment",
    "LNS14000000": "Unemployment rate",
    "LNS11300000": "Labor force participation rate",
    "CES9000000001": "Total government",
    "CES9091000001": "Federal government",
    "CES9092000001": "State government",
    "CES9093000001": "Local government",
}
PAYROLL = ["Nonfarm employment", "Total government", "Federal government", "State government", "Local government"]
GOV = PAYROLL[1:]
LEVELS = GOV[1:]
COLORS = dict(zip(PAYROLL, ["#64748b", "#17365d", "#b45309", "#087e8b", "#4169a1"]))
COLORS.update({
    "Government share": "#16803c",
    "Unemployment rate": "#b45309",
    "Labor force participation rate": "#087e8b",
})

# Read the committed dataset, not the live API, on application runs.
raw = pd.read_csv(DATA)
raw["date"] = pd.to_datetime(raw["date"], format="%Y-%m")
raw["value"] = pd.to_numeric(raw["value"], errors="coerce")
wide = raw.pivot(index="date", columns="series_id", values="value").rename(columns=SERIES)
wide = wide.reindex(index=pd.date_range(wide.index.min(), wide.index.max(), freq="MS"), columns=list(SERIES.values()))
wide.index.name = "Month"
# Restore missing calendar months before computing changes; never forward-fill.
common = wide[PAYROLL].dropna().index
latest = common[-1]
first = common[0]
share = 100 * wide["Total government"] / wide["Nonfarm employment"]
mom = wide[PAYROLL].diff()
yoy = (wide[PAYROLL] / wide[PAYROLL].shift(12) - 1) * 100

st.title("U.S. Labor Statistics Dashboard")
st.subheader("Government Employment Trends & Workforce Planning")
st.caption(f"ECON 8320 | National, seasonally adjusted BLS data | Payroll data through {latest:%B %Y}")

st.sidebar.header("Reporting period")
st.sidebar.caption("Dashboard Version 1.1")
months = wide.index.strftime("%Y-%m").tolist()
start, end = st.sidebar.select_slider("Chart date range", options=months, value=(months[0], months[-1]))
view = wide.loc[start:end]
st.sidebar.caption("Headline indicators and workforce insights use the full dataset; date selection filters charts and comparative tables.")

cols = st.columns(5)
for col, name in zip(cols, ["Nonfarm employment", "Total government", "Federal government", "State government", "Local government"]):
    col.metric(name, f"{wide.loc[latest, name]/1000:,.3f}M")
cols = st.columns(3)
cols[0].metric("Government share of payroll jobs", f"{share.loc[latest]:.2f}%")
for col, name in zip(cols[1:], ["Unemployment rate", "Labor force participation rate"]):
    s = wide[name].dropna()
    col.metric(name, f"{s.iloc[-1]:.1f}%")
    col.caption(f"{s.index[-1]:%B %Y}")

def chart(frame, title, ylabel, key):
    if frame.empty or not frame.notna().any().any():
        st.markdown(f"**{title}**")
        if key == "yoy":
            st.info("Year-over-year comparisons require observations from the same month one year earlier. No valid comparisons are available in the selected period.")
        elif key == "mom":
            st.info("Month-over-month comparisons require an observation from the preceding calendar month.")
        else:
            st.info("No observations are available for the selected period.")
        return

    precision = ".3f" if ylabel == "Millions of jobs" else ".2f"
    if ylabel == "Thousands of jobs":
        precision = ",.0f"

    fig = px.line(
        frame, x=frame.index, y=list(frame.columns),
        markers=True, title=title,
        labels={"x": "Month", "value": ylabel, "variable": "Series"},
        color_discrete_map=COLORS
    )
    fig.update_traces(
        connectgaps=False,
        hovertemplate="%{y:" + precision + "}<extra></extra>"
    )
    fig.update_layout(
        legend_title_text="",
        hovermode="x unified"
    )
    fig.update_xaxes(
        tickformat="%b %Y",
        hoverformat="%B %Y"
    )

    if len(frame.index) == 1:
        month = frame.index[0]
        fig.update_xaxes(
            range=[
                month - pd.Timedelta(days=15),
                month + pd.Timedelta(days=15)
            ],
            tickvals=[month]
        )
    elif len(frame.index) <= 12:
        fig.update_xaxes(dtick="M1")

    st.plotly_chart(fig, key=key)

national, government, compare, insights, method = st.tabs(["National Labor Market", "Government Employment", "Comparative Analysis", "Workforce Planning", "Data & Methodology"])
with national:
    chart(view[["Nonfarm employment"]]/1000, "Total nonfarm payroll employment", "Millions of jobs", "nonfarm")
    chart(view[["Unemployment rate"]], "Unemployment rate", "Percent", "unemployment")
    chart(view[["Labor force participation rate"]], "Labor force participation rate", "Percent", "participation")
    st.caption("October 2025 household survey observations are unavailable; gaps are not interpolated.")
with government:
    chart(view[["Total government"]]/1000, "Total government employment", "Millions of jobs", "gov")
    chosen = st.multiselect("Government levels", LEVELS, default=LEVELS)
    if chosen:
        chart(view[chosen]/1000, "Employment by level of government", "Millions of jobs", "levels")
with compare:
    st.caption(f"Indexed growth uses {first:%B %Y} = 100, regardless of selected chart dates.")
    indexed = 100 * wide[PAYROLL] / wide.loc[first, PAYROLL]
    chart(indexed.loc[start:end], "Relative employment growth", "Index (baseline = 100)", "index")
    chart(share.rename("Government share").to_frame().loc[start:end], "Government share of nonfarm payroll jobs", "Percent", "share")
    chart(mom.loc[start:end, GOV], "Month-over-month government employment change", "Thousands of jobs", "mom")
    chart(yoy.loc[start:end], "Year-over-year employment growth", "Percent", "yoy")
    reporting_month = view.index[-1]
    st.markdown(f"**Employment comparisons: {reporting_month:%B %Y}**")
    comparison = pd.DataFrame({
        "Monthly change (thousands)": mom.loc[reporting_month],
        "Year-over-year change (%)": yoy.loc[reporting_month]
    }).round(2)
    comparison.index.name = "Employment category"
    st.dataframe(
        comparison.style.format({
            "Monthly change (thousands)": "{:+,.0f}",
            "Year-over-year change (%)": "{:+.2f}%"
        }, na_rep="N/A")
    )
    st.caption("Comparisons use the preceding calendar month and the same month one year earlier, including observations outside the selected chart period when available.")
with insights:
    st.markdown(f"**Analysis period: {first:%B %Y} to {latest:%B %Y}**")
    changes = wide.loc[latest, PAYROLL] - wide.loc[first, PAYROLL]
    growth = 100 * changes / wide.loc[first, PAYROLL]
    workforce = pd.DataFrame({
        "Net change (jobs)": (changes*1000).round().astype(int),
        "Growth (%)": growth.round(2)
    })
    workforce.index.name = "Employment category"
    st.dataframe(
        workforce.style.format({
            "Net change (jobs)": "{:+,d}",
            "Growth (%)": "{:+.2f}%"
        })
    )
    st.write(f"Government employment changed by {growth['Total government']:+.2f}% compared with {growth['Nonfarm employment']:+.2f}% for all nonfarm payroll employment. Government's share changed from {share.loc[first]:.2f}% to {share.loc[latest]:.2f}%.")
    for name in LEVELS:
        st.write(f"{name}: {changes[name]*1000:+,.0f} payroll jobs ({growth[name]:+.2f}%).")
    st.markdown("**Workforce planning implications**")
    st.write("Monitor each level of government separately rather than relying exclusively on aggregate government employment.")

    st.markdown("**Recommended management actions**")

    st.write(
        f"Federal workforce: Employment changed by "
        f"{growth['Federal government']:+.2f}% over the analysis period. "
        "Review agency-level vacancies, workload, service performance, "
        "retirement eligibility and critical skills before adjusting staffing plans."
    )

    st.write(
        f"State and local workforce: Employment changed by "
        f"{growth['State government']:+.2f}% and "
        f"{growth['Local government']:+.2f}%, respectively. "
        "Evaluate recruitment, retention, training and budget requirements "
        "against local service demand."
    )

    st.write(
        "Labor market benchmarking: Compare public-sector employment "
        "trends with nonfarm employment, unemployment and labor force "
        "participation when evaluating recruitment and retention strategies."
    )

    st.write(
        "Ongoing monitoring: Review monthly changes and year-over-year "
        "growth together to distinguish short-term fluctuations from "
        "more sustained workforce trends."
    )
    st.info("Employment counts describe payroll jobs, not vacancies, staffing adequacy, productivity or causes of change. These national aggregates cannot establish agency-specific staffing needs.")
with method:
    st.write("Source: U.S. Bureau of Labor Statistics (BLS), Current Employment Statistics (CES) and Current Population Survey (CPS). All seven series are national and seasonally adjusted.")
    st.markdown(
        "[BLS Public Data API](https://www.bls.gov/developers/) | "
        "[Current Employment Statistics](https://www.bls.gov/ces/) | "
        "[Current Population Survey](https://www.bls.gov/cps/) | "
        "[Employment Situation](https://www.bls.gov/news.release/empsit.toc.htm)"
    )

    st.dataframe(pd.DataFrame([{"Series ID": sid, "Indicator": name, "Unit": "Percent" if sid.startswith("LNS") else "Thousands of jobs"} for sid, name in SERIES.items()]), hide_index=True)

    st.markdown("**Statistical methodology**")
    st.markdown("""
- **Indexed employment:** Current employment / baseline employment × 100.
- **Government share:** Government payroll employment / total nonfarm payroll employment × 100.
- **Monthly change:** Current month employment minus previous month employment.
- **Year-over-year growth:** (Current employment / employment 12 months earlier − 1) × 100.
- **Net employment change:** Latest employment minus baseline employment.
- **Cumulative growth:** (Latest employment / baseline employment − 1) × 100.
- **Unit conversion:** BLS payroll employment is reported in thousands of jobs. Values are divided by 1,000 for charts in millions and multiplied by 1,000 for counts in individual jobs.
""")

    st.caption("CES measures payroll jobs, while CPS measures labor force characteristics of people. These measures are not interchangeable.")

    st.markdown("**Data quality and completeness**")
    expected = wide.size
    available = int(wide.notna().sum().sum())
    st.write(f"Available observations: {available:,} of {expected:,} possible monthly observations ({available/expected:.2%}).")
    missing = wide.isna().stack()
    missing = missing[missing].index.to_frame(index=False)
    if not missing.empty:
        missing.columns = ["Month", "Series"]
        missing["Month"] = missing["Month"].dt.strftime("%Y-%m")
        st.dataframe(missing, hide_index=True)
    st.write("Missing observations are excluded from the stored CSV and restored as empty calendar cells for analysis. No imputation is performed. Historical BLS estimates may be revised.")
    st.write("The separate collection script retrieves and validates BLS data. The dashboard reads the saved CSV. GitHub Actions is configured to refresh the dataset on the 15th of each month at 15:00 UTC. The workflow also supports manual execution and commits updated data when changes are detected.")
    st.download_button("Download BLS dataset (CSV)", DATA.read_bytes(), file_name=DATA.name, mime="text/csv")
    st.markdown("**BLS dataset**")
    display_raw = raw.copy()
    display_raw["date"] = display_raw["date"].dt.strftime("%Y-%m")
    st.dataframe(
        display_raw.rename(columns={
            "series_id": "Series ID",
            "series_name": "Indicator",
            "date": "Month",
            "value": "Value",
            "unit": "Unit"
        }),
        hide_index=True
    )
