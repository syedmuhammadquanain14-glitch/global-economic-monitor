"""Read-only data consistency checks for Global Economic Monitor.

Run: python project_quality_audit.py
Writes only data/analysis/quality_audit.txt. Does not change datasets.
"""
from pathlib import Path
from importlib.metadata import version, PackageNotFoundError
import math
import pandas as pd
from advanced_analysis import analyze

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / "data/processed/master_economic_data.csv"
GLOBAL = ROOT / "data/raw/global_economic_data.csv"
OUT = ROOT / "data/analysis/quality_audit.txt"
ANNUAL_CODES = {
    "GDP": "NY.GDP.MKTP.CD",
    "GDP Growth": "NY.GDP.MKTP.KD.ZG",
    "GDP Per Capita": "NY.GDP.PCAP.CD",
    "Inflation": "FP.CPI.TOTL.ZG",
    "Unemployment": "SL.UEM.TOTL.ZS",
}
MONTHLY = {
    "Exchange Rate", "Workers Remittances", "Monetary Policy Rate",
    "Total Liquid FX Reserves", "Merchandise Exports", "Merchandise Imports",
    "Trade Balance",
}
EXPECTED_COUNTRIES = {"Pakistan", "India", "Bangladesh", "China", "Sri Lanka",
                      "Nepal", "Viet Nam", "United States", "Germany", "World"}
lines = []
failures, warnings = [], []


def report(message):
    lines.append(message)
    print(message)


def check(ok, label, detail="", warning=False):
    status = "PASS" if ok else "REVIEW" if warning else "FAIL"
    report(f"[{status}] {label}" + (f": {detail}" if detail else ""))
    if not ok:
        (warnings if warning else failures).append(label)


def read_checked(path, monthly_allowed):
    df = pd.read_csv(path, dtype={"Period": str} if monthly_allowed else None)
    needed = {"Country", "Year", "Indicator", "Value", "Unit", "Frequency", "Source"}
    if monthly_allowed:
        needed.add("Period")
    missing = needed - set(df.columns)
    if missing:
        raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
    df["Year"] = pd.to_numeric(df["Year"], errors="raise")
    if df["Year"].isna().any() or (df["Year"] % 1 != 0).any():
        raise ValueError(f"{path.name}: invalid reporting year")
    df["Year"] = df["Year"].astype(int)
    df["Value"] = pd.to_numeric(df["Value"], errors="raise")
    df["Frequency"] = df["Frequency"].astype(str).str.strip().str.casefold()
    valid = df["Value"].map(math.isfinite)
    check(valid.all(), f"{path.name} finite numeric values", f"{(~valid).sum()} invalid")
    keys = ["Country", "Indicator", "Frequency", "Period" if monthly_allowed else "Year"]
    count = int(df.duplicated(keys).sum())
    check(count == 0, f"{path.name} duplicate observations", str(count))
    if monthly_allowed:
        annual = df["Frequency"].eq("annual")
        monthly = df["Frequency"].eq("monthly")
        annual_ok = df.loc[annual, "Period"].eq(df.loc[annual, "Year"].astype(str))
        monthly_dates = pd.to_datetime(df.loc[monthly, "Period"], format="%Y-%m", errors="coerce")
        monthly_ok = monthly_dates.dt.year.eq(df.loc[monthly, "Year"])
        check((annual | monthly).all() and annual_ok.all() and monthly_ok.all(),
              "Reporting periods and frequencies consistent")
    else:
        check(df["Frequency"].eq("annual").all(), "All international observations are annual")
    return df


def main():
    report("=== GLOBAL ECONOMIC MONITOR: DATA QUALITY AUDIT ===")
    try:
        master = read_checked(MASTER, True)
        globe = read_checked(GLOBAL, False)
        check(set(master["Country"]) == {"Pakistan"}, "Master dataset is Pakistan only")
        check(set(master["Indicator"]) == set(ANNUAL_CODES) | MONTHLY, "12 expected Pakistan indicators",
              f"{master['Indicator'].nunique()} distinct")
        check(set(globe["Indicator"]) == set(ANNUAL_CODES), "5 expected international indicators")
        check(set(globe["Country"]) == EXPECTED_COUNTRIES, "10 expected economies including World",
              ", ".join(sorted(globe["Country"].unique())))
        annual = master[master["Frequency"].eq("annual")].copy()
        monthly = master[master["Frequency"].eq("monthly")].copy()
        check(set(annual["Indicator"]) == set(ANNUAL_CODES)
              and set(monthly["Indicator"]) == MONTHLY, "Annual and monthly series are correctly classified")

        for name, frame in [("Master", annual), ("International", globe)]:
            if "Indicator Code" in frame.columns:
                codes = frame["Indicator"].map(ANNUAL_CODES)
                check(frame["Indicator Code"].eq(codes).all(), f"{name} World Bank indicator codes")
            else:
                check(False, f"{name} indicator code column available", "Not present; verify source metadata separately", warning=True)

        report(f"Snapshot: {len(master)} domestic observations, {len(globe)} international observations")
        check(len(master) == 1883 and len(globe) == 1290,
              "Matches previously reviewed snapshot", "A changed count may be a legitimate data update", warning=True)
        report("\nCOVERAGE (Pakistan):")
        coverage = master.groupby(["Indicator", "Frequency"]).agg(Count=("Value", "size"), First=("Period", "min"), Last=("Period", "max"))
        report(coverage.to_string())

        # Compare the two independently acquired World Bank Pakistan datasets.
        pk_globe = globe[globe["Country"].eq("Pakistan")]
        comparison = annual.merge(pk_globe, on=["Indicator", "Year"], how="outer", suffixes=("_master", "_global"), indicator=True)
        both = comparison["_merge"].eq("both")
        value_match = comparison.apply(lambda r: math.isclose(r["Value_master"], r["Value_global"], rel_tol=1e-8, abs_tol=1e-8) if r["_merge"] == "both" else False, axis=1)
        check(bool(both.all() and value_match.all()), "Pakistan annual values agree across master and international data",
              f"{int(value_match.sum())}/{len(comparison)} observations match; differences can reflect revisions")
        if not value_match.all():
            report(comparison.loc[~value_match, ["Indicator", "Year", "Value_master", "Value_global", "_merge"]].head(12).to_string(index=False))

        trade_names = ["Merchandise Exports", "Merchandise Imports", "Trade Balance"]
        trade = monthly[monthly["Indicator"].isin(trade_names)].pivot(index="Period", columns="Indicator", values="Value").reindex(columns=trade_names)
        complete = trade.dropna()
        gap = (complete["Merchandise Exports"] - complete["Merchandise Imports"] - complete["Trade Balance"]).abs()
        # One million USD allows for independent rounding in published source tables.
        check(len(complete) > 0 and len(complete) == len(trade) and gap.le(1.0 + 1e-8).all(),
              "Trade balance equals exports minus imports (USD million)",
              f"{len(complete)}/{len(trade)} complete months; maximum rounding discrepancy {gap.max():.6g}")

        report("\nREPRODUCIBLE RESEARCH OUTPUTS:")
        results = analyze(MASTER)
        names = ["annual_macro_analysis.csv", "annual_macro_statistics.csv", "annual_macro_correlations.csv"]
        for name, current in zip(names, results):
            try:
                saved = pd.read_csv(OUT.parent / name)
                pd.testing.assert_frame_equal(saved, current, check_dtype=False, check_exact=False, rtol=1e-7, atol=1e-7)
                check(True, name, "Agrees with recomputation")
            except (OSError, AssertionError, ValueError) as exc:
                check(False, name, str(exc).splitlines()[0] or "Results differ; check source data")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        check(False, "Dataset audit could not finish", str(exc))

    report("\nPACKAGE VERSIONS FOR DOCUMENTATION:")
    for name in ["streamlit", "pandas", "plotly", "requests", "openpyxl", "xlrd"]:
        try:
            report(f"{name}=={version(name)}")
        except PackageNotFoundError:
            report(f"{name}: not installed")
    report("\nSUMMARY:")
    report(f"{len(failures)} failed checks; {len(warnings)} checks to review.")
    report("Automated data consistency checks do not replace source verification or manual browser testing.")
    report("No input dataset was modified.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Report saved to: {OUT}")
    if failures:
        print("Review failed checks before deployment.")
    else:
        print("Automated data quality audit completed without failed checks.")


if __name__ == "__main__":
    main()
