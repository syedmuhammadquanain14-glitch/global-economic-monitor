"""Global Economic Monitor — standalone research-enhanced Streamlit dashboard."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / "data/processed/master_economic_data.csv"
GLOBAL = ROOT / "data/raw/global_economic_data.csv"
NAVY, TEAL, RED, BLUE = "#16324F", "#087F78", "#B54845", "#326DB3"
RATES = {"GDP Growth", "Inflation", "Unemployment", "Monetary Policy Rate"}
TRADE = ["Merchandise Exports", "Merchandise Imports", "Trade Balance"]
DEFINITIONS = {
    "GDP": "Gross domestic product at current US dollars (nominal, not inflation-adjusted).",
    "GDP Growth": "Annual percentage growth of real GDP.",
    "GDP Per Capita": "GDP per person at current US dollars; not a purchasing-power measure.",
    "Inflation": "Annual percentage change in consumer prices.",
    "Unemployment": "Share of the labour force unemployed, modeled ILO estimate.",
    "Exchange Rate": "Pakistani rupees per US dollar; a higher value indicates a weaker rupee against the dollar.",
    "Monetary Policy Rate": "SBP policy rate prevailing at month-end, reconstructed from official rate changes.",
    "Total Liquid FX Reserves": "Total liquid foreign exchange reserves, not just SBP-held reserves.",
    "Workers Remittances": "Monthly workers' remittance inflows.",
    "Merchandise Exports": "Goods exports, BPM6, FOB, original (not seasonally adjusted) series.",
    "Merchandise Imports": "Goods imports, BPM6, FOB, original (not seasonally adjusted) series.",
    "Trade Balance": "Goods exports minus goods imports; negative values denote a deficit.",
}
st.set_page_config(page_title="Global Economic Monitor", page_icon="🌐", layout="wide")
st.markdown("""
<style>
[data-testid="stMetricValue"] {font-size: 1.75rem;}
[data-testid="stMetricLabel"] {font-weight: 600;}
[data-testid="stSidebar"] {border-right: 1px solid #dce3e8;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data(path, modified_at, annual_only=False):
    df = pd.read_csv(path, dtype={"Period": str} if not annual_only else None)
    required = {"Country", "Year", "Indicator", "Value", "Unit", "Frequency", "Source"}
    if not annual_only:
        required.add("Period")
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
    df["Year"] = pd.to_numeric(df["Year"], errors="raise").astype(int)
    df["Value"] = pd.to_numeric(df["Value"], errors="raise")
    if annual_only:
        df["Period"] = df["Year"].astype(str)
    df["Period"] = df["Period"].astype(str).str.strip()
    annual = df["Frequency"].str.casefold().eq("annual")
    df["Date"] = pd.NaT
    df.loc[annual, "Date"] = pd.to_datetime(df.loc[annual, "Year"].astype(str), format="%Y")
    df.loc[~annual, "Date"] = pd.to_datetime(df.loc[~annual, "Period"], format="%Y-%m", errors="raise")
    if df[["Date", "Value"]].isna().any().any():
        raise ValueError(f"{path.name}: missing dates or values; review the cleaning scripts.")
    if df.duplicated(["Country", "Indicator", "Frequency", "Period"]).any():
        raise ValueError(f"{path.name}: duplicate observations; review the cleaning scripts.")
    return df.sort_values(["Country", "Indicator", "Date"]).reset_index(drop=True)

try:
    master = load_data(MASTER, MASTER.stat().st_mtime)
    global_data = load_data(GLOBAL, GLOBAL.stat().st_mtime, True)
except (OSError, ValueError, TypeError) as exc:
    st.error(f"Data could not be loaded: {exc}")
    st.info("Keep this script in the main Global Economic Monitor folder, alongside app.py and the data folder.")
    st.stop()

pak = master[master["Country"].eq("Pakistan")].copy()

def series(indicator):
    return pak[pak["Indicator"].eq(indicator)].sort_values("Date")

def format_value(value, indicator, unit):
    if unit in ("%", "Percent") or indicator in RATES:
        return f"{value:,.2f}%"
    if indicator == "Exchange Rate":
        return f"PKR {value:,.2f}/USD"
    if unit == "Million USD":
        return f"{'-' if value < 0 else ''}${abs(value)/1000:,.2f} bn"
    if indicator == "GDP":
        return f"${value/1e9:,.2f} bn"
    if unit == "USD":
        return f"${value:,.0f}"
    return f"{value:,.2f} {unit}"

def yoy(row, history):
    prior = history[history["Date"].eq(row["Date"] - pd.DateOffset(years=1))]
    if prior.empty:
        return None, "unavailable"
    previous = prior.iloc[-1]["Value"]
    current = row["Value"]
    if row["Indicator"] in RATES:
        return current - previous, "pp"
    if row["Indicator"] == "Trade Balance":
        return current - previous, "USD million"
    if previous <= 0:
        return None, "unavailable"
    return (current / previous - 1) * 100, "%"

def change_text(row, history):
    change, unit = yoy(row, history)
    if change is None:
        return "YoY: unavailable"
    return f"YoY: {change:+,.2f}{'%' if unit == '%' else ' ' + unit}"

def metric_box(indicator, history, row=None):
    with st.container(border=True):
        if history.empty:
            st.metric(indicator, "No data")
            return
        if row is None:
            row = history.iloc[-1]
        st.metric(indicator, format_value(row["Value"], indicator, row["Unit"]))
        st.caption(f"{row['Period']} · {row['Source']}")
        st.caption(change_text(row, history))
        status = row.get("Data Status")
        if pd.notna(status) and str(status).strip():
            st.caption(f"Status: {status}")

def year_range(df, label, key):
    years = df["Year"]
    lo, hi = int(years.min()), int(years.max())
    if lo == hi:
        st.caption(f"{label}: {lo}")
        return lo, hi
    return st.slider(label, lo, hi, (lo, hi), key=key)

def filtered(df, bounds):
    return df[df["Year"].between(*bounds)].copy()

def chart_units(df, indicator):
    result = df.copy()
    unit = str(result["Unit"].iloc[0])
    label = unit
    result["Chart Value"] = result["Value"]
    if indicator == "GDP":
        result["Chart Value"] = result["Value"] / 1e9
        label = "USD billion (current prices)"
    elif unit == "Million USD":
        result["Chart Value"] = result["Value"] / 1000
        label = "USD billion"
    return result, label

def polish(fig, y_title, x_title="Year"):
    fig.update_layout(template="plotly_white", height=430, margin=dict(l=15, r=15, t=30, b=15),
                      xaxis_title=x_title, yaxis_title=y_title, hovermode="x unified",
                      legend_title_text="", font=dict(color=NAVY), legend=dict(orientation="h", y=-0.22))
    return fig

def show_table(df, name):
    view = df.drop(columns=["Date", "Chart Value"], errors="ignore")
    with st.expander("View underlying data"):
        st.dataframe(view, hide_index=True, width="stretch")
    st.download_button("Download selected data (CSV)", view.to_csv(index=False).encode("utf-8"),
                       file_name=name, mime="text/csv", key=name)

st.sidebar.title("Global Economic Monitor")
st.sidebar.caption("Pakistan and international macroeconomic data")
page = st.sidebar.radio("Navigation", ["Overview", "Pakistan indicators", "External sector",
                                      "International comparison", "Economic research", "Data & methodology"])
st.sidebar.divider()
st.sidebar.caption("Sources: World Bank · State Bank of Pakistan")
st.sidebar.caption("Annual and monthly reporting periods are shown separately.")

if page == "Overview":
    st.title("Pakistan Economic Overview")
    st.caption("Latest recorded observations, with year-over-year changes and reporting periods.")
    st.subheader("Annual macroeconomic indicators")
    for col, indicator in zip(st.columns(3), ["GDP Growth", "Inflation", "Unemployment"]):
        with col:
            metric_box(indicator, series(indicator))
    st.subheader("Monthly economic indicators")
    for group in [["Exchange Rate", "Monetary Policy Rate", "Total Liquid FX Reserves"],
                  ["Workers Remittances", "Trade Balance", "Merchandise Exports"]]:
        for col, indicator in zip(st.columns(3), group):
            with col:
                metric_box(indicator, series(indicator))
    st.subheader("Economic context")
    growth, inflation, balance = (series(i) for i in ["GDP Growth", "Inflation", "Trade Balance"])
    if not growth.empty and not inflation.empty:
        g, i = growth.iloc[-1], inflation.iloc[-1]
        st.write(f"Real GDP growth was **{g['Value']:.2f}%** in {g['Period']}, while annual consumer-price inflation was **{i['Value']:.2f}%** in {i['Period']}. These describe output and price changes, not their causes.")
    if not balance.empty:
        b = balance.iloc[-1]
        direction = "deficit" if b["Value"] < 0 else "surplus" if b["Value"] > 0 else "balance"
        st.write(f"The goods trade position in {b['Period']} was a **{direction} of USD {abs(b['Value'])/1000:.2f} billion**.")
    st.info("Select a page in the sidebar to explore historical trends, trade and international comparisons. Latest periods differ across datasets.")

elif page == "Pakistan indicators":
    st.title("Pakistan Indicator Explorer")
    indicator = st.selectbox("Economic indicator", sorted(pak["Indicator"].unique()))
    history = series(indicator)
    st.caption(DEFINITIONS.get(indicator, ""))
    subset = filtered(history, year_range(history, "Year range", "pak_years"))
    if subset.empty:
        st.warning("No observations for the selected time range.")
        st.stop()
    latest = subset.iloc[-1]
    a,b,c = st.columns(3)
    with a:
        metric_box(indicator, history, latest)
    b.metric("Observations in range", f"{len(subset):,}")
    c.metric("Reporting frequency", str(latest["Frequency"]))
    plot, unit = chart_units(subset, indicator)
    annual = str(latest["Frequency"]).casefold() == "annual"
    x = "Year" if annual else "Date"
    # Explicitly insert absent periods so lines do not bridge missing observations.
    index = pd.date_range(plot["Date"].min(), plot["Date"].max(), freq="YS" if annual else "MS")
    curve = plot.set_index("Date").reindex(index).rename_axis("Date").reset_index()
    curve["Year"] = curve["Date"].dt.year
    fig = px.line(curve, x=x, y="Chart Value", markers=annual, color_discrete_sequence=[TEAL])
    fig.update_traces(connectgaps=False, hovertemplate="%{y:,.2f}<extra></extra>")
    st.plotly_chart(polish(fig, unit, "Year" if annual else "Month"), width="stretch")
    st.caption(f"Source: {latest['Source']} · Latest selected period: {latest['Period']} · YoY uses the same period one year earlier, even outside the selected range.")
    show_table(subset, "pakistan_indicator.csv")

elif page == "External sector":
    st.title("External Sector Analysis")
    st.caption("Monthly merchandise trade — BPM6, original series, goods FOB.")
    history = pak[pak["Indicator"].isin(TRADE)].copy()
    if history.empty:
        st.warning("No merchandise trade data is available.")
        st.stop()
    subset = filtered(history, year_range(history, "Trade analysis period", "trade_years"))
    wide = subset.pivot(index="Date", columns="Indicator", values="Value").sort_index()
    wide = wide.reindex(columns=TRADE)
    complete = wide.dropna(subset=TRADE)
    if complete.empty:
        st.warning("No complete common month for exports, imports and trade balance.")
        st.stop()
    latest_date = complete.index[-1]
    st.caption(f"Latest common reporting month in range: {latest_date:%Y-%m}")
    for col, indicator in zip(st.columns(3), TRADE):
        hist = series(indicator)
        with col:
            metric_box(indicator, hist, hist[hist["Date"].eq(latest_date)].iloc[-1])
    exports, imports, balance = complete.loc[latest_date, TRADE].tolist()
    if imports > 0:
        st.metric("Export coverage of imports", f"{100*exports/imports:.1f}%")
        st.caption("Goods exports as a percentage of goods imports; this does not include services or income flows.")
        st.write(f"In {latest_date:%B %Y}, goods exports covered {100*exports/imports:.1f}% of goods imports. "
                 f"The goods trade {'deficit' if balance < 0 else 'surplus' if balance > 0 else 'balance'} was USD {abs(balance)/1000:.2f} billion.")
    index = pd.date_range(wide.index.min(), wide.index.max(), freq="MS")
    wide = wide.reindex(index).rename_axis("Date")
    st.subheader("Exports and imports")
    lines = wide[TRADE[:2]].div(1000).reset_index().melt(id_vars="Date", var_name="Indicator", value_name="USD billion")
    fig = px.line(lines, x="Date", y="USD billion", color="Indicator",
                  color_discrete_map={TRADE[0]: TEAL, TRADE[1]: BLUE})
    fig.update_traces(connectgaps=False)
    st.plotly_chart(polish(fig, "USD billion", "Month"), width="stretch")
    st.subheader("Goods trade balance")
    fig = go.Figure(go.Bar(x=wide.index, y=wide["Trade Balance"]/1000,
                          marker_color=[RED if pd.notna(x) and x < 0 else TEAL for x in wide["Trade Balance"]],
                          hovertemplate="%{x|%Y-%m}: USD %{y:,.2f} bn<extra></extra>"))
    fig.add_hline(y=0, line_color=NAVY, line_width=1)
    st.plotly_chart(polish(fig, "USD billion", "Month"), width="stretch")
    st.caption("Negative bars = trade deficit. Positive bars = surplus. Monthly data are not seasonally adjusted.")
    show_table(subset, "pakistan_trade.csv")

elif page == "International comparison":
    st.title("International Economic Comparison")
    st.caption("Compare World Bank annual indicators across selected countries and the World aggregate.")
    indicator = st.selectbox("Indicator", sorted(global_data["Indicator"].unique()), key="global_indicator")
    st.caption(DEFINITIONS.get(indicator, ""))
    pool = global_data[global_data["Indicator"].eq(indicator)]
    options = sorted(pool["Country"].unique())
    default = [c for c in ["Pakistan", "India", "Bangladesh", "China", "Viet Nam", "World"] if c in options]
    countries = st.multiselect("Economies", options, default=default or options[:1])
    bounds = year_range(pool, "Comparison years", "global_years")
    if not countries:
        st.info("Select at least one economy.")
        st.stop()
    subset = filtered(pool[pool["Country"].isin(countries)], bounds)
    if subset.empty:
        st.warning("No observations for the selected economies and years.")
        st.stop()
    mode = "Actual values"
    if indicator in {"GDP", "GDP Per Capita"}:
        mode = st.radio("Comparison view", ["Actual values", "Index (first selected year = 100)"], horizontal=True)
    plot, unit = chart_units(subset, indicator)
    grid = pd.MultiIndex.from_product([countries, range(bounds[0], bounds[1]+1)], names=["Country", "Year"])
    plot = plot.set_index(["Country", "Year"]).reindex(grid).reset_index()
    if mode.startswith("Index"):
        base = plot[plot["Year"].eq(bounds[0])].set_index("Country")["Chart Value"]
        valid = base[base.notna() & base.gt(0)]
        omitted = sorted(set(countries) - set(valid.index))
        if omitted:
            st.warning("No valid base-year value for: " + ", ".join(omitted) + ". These economies are omitted from the indexed chart.")
        plot = plot[plot["Country"].isin(valid.index)].copy()
        plot["Chart Value"] = plot["Chart Value"] / plot["Country"].map(valid) * 100
        unit = f"Index ({bounds[0]} = 100)"
        st.caption("Nominal USD index: measures relative change from a common base year, not real growth or purchasing-power parity.")
    if not plot.empty:
        fig = px.line(plot, x="Year", y="Chart Value", color="Country", markers=True,
                      color_discrete_map={"Pakistan": TEAL, "World": "#8B96A3"},
                      color_discrete_sequence=px.colors.qualitative.Dark24)
        fig.update_traces(connectgaps=False)
        st.plotly_chart(polish(fig, unit), width="stretch")
    else:
        st.warning("No valid indexed observations. Choose another base year or actual values.")
    st.subheader("Compare the same year")
    years = sorted(subset["Year"].unique(), reverse=True)
    year = st.selectbox("Benchmark year", years)
    benchmark = subset[subset["Year"].eq(year)]
    missing = sorted(set(countries) - set(benchmark["Country"]))
    if missing:
        st.caption(f"No observation for {year}: {', '.join(missing)}.")
    bar, label = chart_units(benchmark, indicator)
    bar = bar.sort_values("Chart Value")
    fig = px.bar(bar, x="Chart Value", y="Country", orientation="h",
                 color_discrete_sequence=[BLUE])
    st.plotly_chart(polish(fig, "Economy", label), width="stretch")
    st.caption("Bars show actual values in the same reporting year. The World is an aggregate, not a country.")
    show_table(subset, "international_comparison.csv")

elif page == "Economic research":
    st.title("Economic Research & Analysis")
    st.caption("Pakistan | Annual macroeconomic indicators from the World Bank")

    # Reuse the same analysis functions as the standalone script so results
    # are consistent and recalculated whenever the master data changes.
    try:
        from advanced_analysis import analyze
        @st.cache_data
        def research_data(path, modified_at):
            return analyze(path)
        annual, stats, correlations = research_data(MASTER, MASTER.stat().st_mtime)
    except (ImportError, OSError, ValueError, TypeError) as exc:
        st.error(f"Research data could not be prepared: {exc}")
        st.info("Keep advanced_analysis.py alongside this dashboard file and check the master dataset.")
        st.stop()

    indicators = ["GDP Growth", "Inflation", "Unemployment"]
    start, end = int(annual["Year"].min()), int(annual["Year"].max())
    complete = len(annual.dropna(subset=indicators))
    latest = annual.iloc[-1]
    window = f"{int(latest['Year']) - 4}–{int(latest['Year'])}"
    growth_mean = latest["GDP Growth 5Y Mean"]
    volatility = latest["GDP Growth 5Y Volatility"]
    st.markdown(f"**Research question:** How have Pakistan's real output growth, consumer-price inflation and unemployment evolved over {start}–{end}, and how are these indicators associated?")

    c1, c2, c3 = st.columns(3)
    for col, label, value, caption in [
        (c1, "Matched annual observations", str(complete), f"All three indicators · {start}–{end}"),
        (c2, "Five-year mean GDP growth", f"{growth_mean:.2f}%" if pd.notna(growth_mean) else "Unavailable", window),
        (c3, "Five-year growth volatility", f"{volatility:.2f} pp" if pd.notna(volatility) else "Unavailable", window),
    ]:
        with col:
            with st.container(border=True):
                st.metric(label, value)
                st.caption(caption)

    st.subheader("Annual macroeconomic trends")
    st.caption("All series are annual percentage rates; they measure different economic concepts.")
    trend = annual.melt(id_vars="Year", value_vars=indicators, var_name="Indicator", value_name="Percent")
    colors = {"GDP Growth": TEAL, "Inflation": RED, "Unemployment": BLUE}
    fig = px.line(trend, x="Year", y="Percent", color="Indicator", markers=True, color_discrete_map=colors)
    fig.update_traces(connectgaps=False)
    st.plotly_chart(polish(fig, "Percent"), width="stretch")

    st.subheader("Growth stability: five-year rolling statistics")
    st.caption("Each observation uses a complete five-year window ending in the displayed year.")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Annual GDP growth vs rolling average**")
        fig = go.Figure()
        fig.add_scatter(x=annual["Year"], y=annual["GDP Growth"], name="Annual GDP growth", mode="lines+markers", line=dict(color="#A1B3C5"), connectgaps=False)
        fig.add_scatter(x=annual["Year"], y=annual["GDP Growth 5Y Mean"], name="Five-year mean", mode="lines", line=dict(color=TEAL, width=3), connectgaps=False)
        st.plotly_chart(polish(fig, "Percent"), width="stretch")
    with col2:
        st.markdown("**Rolling standard deviation**")
        fig = px.line(annual, x="Year", y="GDP Growth 5Y Volatility", color_discrete_sequence=[BLUE])
        fig.update_traces(connectgaps=False, name="Volatility")
        st.plotly_chart(polish(fig, "Percentage points"), width="stretch")
    st.caption("A higher rolling standard deviation indicates greater variability in real GDP growth. It is not a measure of inflation or financial market risk.")

    st.subheader("Descriptive statistics")
    st.caption(f"Full available sample: {start}–{end}. Values are percent, except standard deviation (percentage points), observation counts and years.")
    st.dataframe(stats.round(3), hide_index=True, width="stretch")

    st.subheader("Macroeconomic correlations")
    st.caption("Pearson correlation ranges from −1 to +1. Each estimate uses only years in which both indicators are observed.")
    st.dataframe(correlations.round(3), hide_index=True, width="stretch")

    pairs = list(zip(correlations["Indicator 1"], correlations["Indicator 2"]))
    pair = st.selectbox("Explore an indicator pair", pairs, format_func=lambda x: f"{x[0]} vs {x[1]}")
    x, y = pair
    matched = annual[["Year", x, y]].dropna()
    result = correlations.loc[correlations["Indicator 1"].eq(x) & correlations["Indicator 2"].eq(y)].iloc[0]
    r = result["Pearson Correlation"]
    left, right = st.columns(2)
    left.metric("Pearson r", f"{r:+.3f}" if pd.notna(r) else "Unavailable")
    right.metric("Matched years", f"{int(result['Matched Years'])}")
    if not matched.empty:
        fig = px.scatter(matched, x=x, y=y, hover_data={"Year": True, x: ":.2f", y: ":.2f"}, color_discrete_sequence=[TEAL])
        fig.update_traces(marker=dict(size=9, opacity=0.85))
        fig = polish(fig, f"{y} (%)", f"{x} (%)")
        fig.update_layout(hovermode="closest")
        st.plotly_chart(fig, width="stretch")
    if pd.notna(r):
        strength = abs(r)
        description = "weak" if strength < 0.3 else "moderate" if strength < 0.7 else "strong"
        direction = "negative" if r < 0 else "positive" if r > 0 else "zero"
        interpretation = ("The estimated linear association is zero."
                          if r == 0 else
                          f"The sample shows a {description} {direction} linear association (r = {r:+.3f}).")
        st.write(interpretation + " This does not establish that one indicator causes changes in the other.")
    st.info("Research limitations: annual correlations are descriptive, not causal. Small samples, time dependence, omitted variables, common shocks, revisions and differences in measurement can influence these results. The growth–unemployment correlation is not a formal test of Okun's law, which commonly uses unemployment changes or output gaps. No missing data are imputed.")
    st.caption("The qualitative correlation strength labels are descriptive conventions, not statistical significance tests.")

    st.subheader("Reproducible results")
    st.caption("These downloads are calculated from the current master dataset using advanced_analysis.py.")
    for filename, frame, label in [
        ("annual_macro_analysis.csv", annual, "Download annual series & rolling statistics"),
        ("annual_macro_statistics.csv", stats, "Download descriptive statistics"),
        ("annual_macro_correlations.csv", correlations, "Download correlations"),
    ]:
        st.download_button(label, frame.to_csv(index=False, float_format="%.8f").encode("utf-8"), filename, "text/csv", key="research_" + filename)

else:
    st.title("Data, Sources & Methodology")
    st.caption("Definitions, coverage and responsible interpretation.")
    a,b,c = st.columns(3)
    a.metric("Pakistan indicators", master["Indicator"].nunique())
    b.metric("Pakistan observations", f"{len(master):,}")
    c.metric("International economies", global_data["Country"].nunique())
    st.subheader("Data coverage")
    coverage = master.groupby(["Indicator", "Frequency", "Unit", "Source"], dropna=False).agg(
        Observations=("Value", "count"), First_period=("Period", "min"), Latest_period=("Period", "max")
    ).reset_index()
    st.dataframe(coverage, hide_index=True, width="stretch")
    st.subheader("Indicator definitions")
    st.dataframe(pd.DataFrame(list(DEFINITIONS.items()), columns=["Indicator", "Definition"]),
                 hide_index=True, width="stretch")
    st.subheader("Sources and limitations")
    st.markdown("""
- [World Bank Open Data](https://data.worldbank.org/): annual macroeconomic indicators.
- [State Bank of Pakistan](https://www.sbp.org.pk/): monthly exchange rates, reserves, remittances, policy rate and goods trade.
- The monthly policy rate is reconstructed using official effective-date rate changes.
- Annual and monthly observations remain separate. Reporting dates are not equivalent to retrieval dates.
- Year-over-year changes in rates are expressed in percentage points; trade-balance changes in USD millions; other positive-base series in relative percent.
- Research statistics use annual data only. Five-year rolling windows require consecutive observed years; Pearson correlations use matched years and are descriptive.
- Missing periods are not imputed. Missing observations and revised/provisional figures may affect comparisons.
- Current-dollar GDP and GDP per capita are nominal; exchange rates and prices influence their movements.
- The dashboard provides descriptive economic analysis and does not establish causality.
""")
    st.caption(f"International dataset: {len(global_data):,} recorded observations. Missing country-year-indicator combinations are left blank.")
    st.download_button("Download Pakistan master dataset", MASTER.read_bytes(), MASTER.name, "text/csv")
    st.download_button("Download international dataset", GLOBAL.read_bytes(), GLOBAL.name, "text/csv")
    st.divider()
    st.write("Developed by Syed Muhammad Quanain · Economics graduate")

