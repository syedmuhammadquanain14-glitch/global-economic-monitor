"""Global Economic Monitor: reproducible annual macroeconomic analysis.

Run from the main project folder with:
    python advanced_analysis.py

Input: data/processed/master_economic_data.csv
Outputs: data/analysis/ (three CSV files)
No additional packages beyond pandas are required.
"""

from pathlib import Path
from itertools import combinations
import pandas as pd

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "data" / "processed" / "master_economic_data.csv"
OUTPUT = ROOT / "data" / "analysis"
INDICATORS = ["GDP Growth", "Inflation", "Unemployment"]


def analyze(path):
    data = pd.read_csv(path)
    required = {"Country", "Year", "Indicator", "Value", "Frequency"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    annual = data.loc[
        data["Country"].eq("Pakistan")
        & data["Frequency"].astype(str).str.strip().str.casefold().eq("annual")
        & data["Indicator"].isin(INDICATORS),
        ["Year", "Indicator", "Value"]
    ].copy()
    if annual.empty:
        raise ValueError("No matching annual observations for Pakistan.")
    annual["Year"] = pd.to_numeric(annual["Year"], errors="raise")
    if annual["Year"].isna().any() or (annual["Year"] % 1 != 0).any():
        raise ValueError("Invalid annual reporting year.")
    annual["Year"] = annual["Year"].astype(int)
    annual["Value"] = pd.to_numeric(annual["Value"], errors="raise")
    if annual.duplicated(["Year", "Indicator"]).any():
        raise ValueError("Duplicate annual observations. Check the master data.")

    wide = annual.pivot(index="Year", columns="Indicator", values="Value")
    missing_indicators = set(INDICATORS) - set(wide.columns)
    if missing_indicators:
        raise ValueError(f"Missing indicators: {sorted(missing_indicators)}")
    years = range(int(wide.index.min()), int(wide.index.max()) + 1)
    wide = wide.reindex(index=years, columns=INDICATORS)
    wide.index.name = "Year"
    wide.columns.name = None

    # Full consecutive five-year windows only; no missing values filled.
    wide["GDP Growth 5Y Mean"] = wide["GDP Growth"].rolling(5, min_periods=5).mean()
    wide["GDP Growth 5Y Volatility"] = wide["GDP Growth"].rolling(5, min_periods=5).std(ddof=1)

    statistics = []
    for indicator in INDICATORS:
        values = wide[indicator].dropna()
        statistics.append({
            "Indicator": indicator,
            "Unit": "Percent",
            "Observations": len(values),
            "First Year": int(values.index.min()) if len(values) else None,
            "Latest Year": int(values.index.max()) if len(values) else None,
            "Mean": values.mean(),
            "Median": values.median(),
            "Standard Deviation (pp)": values.std(ddof=1),
            "Minimum": values.min(),
            "Maximum": values.max(),
            "Latest Value": values.iloc[-1] if len(values) else None,
        })

    correlations = []
    for a, b in combinations(INDICATORS, 2):
        matched = wide[[a, b]].dropna()
        n = len(matched)
        r = matched[a].corr(matched[b]) if n >= 3 and matched[a].nunique() > 1 and matched[b].nunique() > 1 else float("nan")
        correlations.append({
            "Indicator 1": a,
            "Indicator 2": b,
            "Matched Years": n,
            "First Matched Year": int(matched.index.min()) if n else None,
            "Last Matched Year": int(matched.index.max()) if n else None,
            "Pearson Correlation": r,
        })
    return wide.reset_index(), pd.DataFrame(statistics), pd.DataFrame(correlations)


def main():
    try:
        annual, stats, correlations = analyze(INPUT)
    except (OSError, ValueError, TypeError) as exc:
        raise SystemExit(f"Analysis stopped: {exc}") from exc

    OUTPUT.mkdir(parents=True, exist_ok=True)
    annual.to_csv(OUTPUT / "annual_macro_analysis.csv", index=False, float_format="%.8f")
    stats.to_csv(OUTPUT / "annual_macro_statistics.csv", index=False, float_format="%.8f")
    correlations.to_csv(OUTPUT / "annual_macro_correlations.csv", index=False, float_format="%.8f")

    print("\n=== PAKISTAN: ANNUAL ECONOMIC RESEARCH ===")
    print(f"Year range: {annual['Year'].min()}-{annual['Year'].max()}")
    print(f"Complete matched annual observations: {annual[INDICATORS].dropna().shape[0]}")
    print("\nDESCRIPTIVE STATISTICS")
    print(stats[["Indicator", "Observations", "Mean", "Median",
                 "Standard Deviation (pp)", "Minimum", "Maximum"]].round(3).to_string(index=False))
    print("\nPEARSON CORRELATIONS")
    print(correlations[["Indicator 1", "Indicator 2", "Matched Years",
                        "Pearson Correlation"]].round(3).to_string(index=False))
    print("\nLATEST FIVE-YEAR GDP GROWTH WINDOW")
    print(annual[["Year", "GDP Growth 5Y Mean", "GDP Growth 5Y Volatility"]].tail(1).round(3).to_string(index=False))
    print("\nInterpretation: all three inputs are annual percentage rates.")
    print("The rolling volatility is the sample standard deviation in percentage points.")
    print("Rolling statistics require five consecutive years with available data.")
    print("Pearson correlations are descriptive; they do not establish causality.")
    print("Common shocks, trends, measurement and small samples may affect results.")
    print(f"\nSaved three analysis CSV files to: {OUTPUT}")
    print("Advanced economic analysis completed successfully!")


if __name__ == "__main__":
    main()
