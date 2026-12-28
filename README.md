# Global Economic Monitor

**An interactive macroeconomic monitoring and exploratory research dashboard for Pakistan and selected international economies.**

**Project owner:** Syed Muhammad Quanain | Economics graduate  
**Release snapshot:** December 2026 | Version 3 | Cloud deployment and quality assurance completed; public release pending

## Project overview

Global Economic Monitor brings annual macroeconomic indicators and monthly Pakistani economic statistics into a single interactive dashboard. Its purpose is to improve access to official economic data, support informed interpretation of economic conditions, and demonstrate reproducible exploratory economic analysis.

This independent portfolio project combines economic data collection, cleaning, validation, visualization and statistical analysis. Development involved AI-assisted coding alongside hands-on data acquisition, execution, verification and review.

## Dashboard sections

1. **Economic Overview** — latest available indicators for Pakistan, reporting periods and year-over-year changes.
2. **Pakistan Indicator Explorer** — historical trends, year filters, units, source labels and CSV exports.
3. **External Sector Analysis** — merchandise exports, imports, trade balance and export coverage of imports.
4. **International Comparison** — five annual indicators across nine countries and the World aggregate, with common-year benchmarks and indexed nominal GDP comparisons.
5. **Economic Research & Analysis** — annual macroeconomic trends, descriptive statistics, rolling growth and volatility, and pairwise Pearson correlations with interactive scatter plots.
6. **Data & Methodology** — data coverage, sources, indicator definitions and analytical limitations.

The interface uses a navy-and-teal Streamlit theme.

## Data coverage

The December 2026 project snapshot contains **1,883 domestic observations** covering 12 indicators, and **1,290 international observations** covering five indicators and ten economies. The international dataset includes Pakistan, so these counts should not be added as if they were independent observations.

### Pakistan indicators

| Indicator | Frequency | Unit | Source | Observations | First period | Latest period |
|---|---|---|---|---:|---|---|
| GDP | Annual | Current USD | World Bank | 26 | 2000 | 2025 |
| GDP Growth | Annual | Percent, real growth | World Bank | 26 | 2000 | 2025 |
| GDP Per Capita | Annual | Current USD per person | World Bank | 26 | 2000 | 2025 |
| Inflation | Annual | CPI change, percent | World Bank | 26 | 2000 | 2025 |
| Unemployment | Annual | Percent of labour force, modeled ILO estimate | World Bank / ILO | 26 | 2000 | 2025 |
| Exchange Rate | Monthly | PKR per USD | SBP | 323 | 2000-01 | 2026-11 |
| Workers Remittances | Monthly | USD million | SBP | 323 | 2000-01 | 2026-11 |
| Total Liquid FX Reserves | Monthly | USD million | SBP | 197 | 2010-07 | 2026-11 |
| Monetary Policy Rate | Monthly | Percent, month-end prevailing rate | SBP official rate decisions; reconstructed series | 139 | 2015-05 | 2026-11 |
| Merchandise Exports | Monthly | USD million, goods FOB | SBP | 257 | 2005-07 | 2026-11 |
| Merchandise Imports | Monthly | USD million, goods FOB | SBP | 257 | 2005-07 | 2026-11 |
| Trade Balance | Monthly | USD million, goods FOB | SBP / calculated check | 257 | 2005-07 | 2026-11 |

Domestic GDP values and other USD-million series may be rescaled to USD billions within the interface for readability. The stored data retain their original documented units.

### International data

The selected economies are Pakistan, India, Bangladesh, Sri Lanka, Nepal, China, Viet Nam, the United States, Germany and the World aggregate. Five annual indicators span 2000–2025. There are 1,290 recorded observations out of 1,300 possible country/economy–indicator–year combinations; missing observations remain unfilled. The World is a benchmark aggregate, not an additional country.

## Data sources and attribution

### World Bank World Development Indicators (WDI)

Annual observations were obtained through the [World Bank Indicators API](https://api.worldbank.org/v2/) and normalized into CSV files.

| Series | WDI indicator code |
|---|---|
| GDP (current US$) | [NY.GDP.MKTP.CD](https://data.worldbank.org/indicator/NY.GDP.MKTP.CD) |
| GDP growth (annual %) | [NY.GDP.MKTP.KD.ZG](https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG) |
| GDP per capita (current US$) | [NY.GDP.PCAP.CD](https://data.worldbank.org/indicator/NY.GDP.PCAP.CD) |
| Inflation, consumer prices (annual %) | [FP.CPI.TOTL.ZG](https://data.worldbank.org/indicator/FP.CPI.TOTL.ZG) |
| Unemployment, total (% of total labour force), modeled ILO estimate | [SL.UEM.TOTL.ZS](https://data.worldbank.org/indicator/SL.UEM.TOTL.ZS) |

The unemployment indicator uses the International Labour Organization's ILO modeled estimates, not Pakistan's national labour-force survey unemployment series. The source definition matters when interpreting the low early-period observations.

### State Bank of Pakistan (SBP)

Monthly observations were collected from the [SBP Economic Data page](https://www.sbp.org.pk/economic-data), source workbooks, and official SBP monetary policy rate changes. The [SBP EasyData portal](https://easydata.sbp.org.pk/) provides additional access to official economic series.

Trade data represent original monthly merchandise goods exports and imports under BPM6, FOB valuation, not seasonally adjusted. The trade balance is goods exports minus goods imports; it is not the complete current account balance. Total liquid foreign exchange reserves include the published total, not only SBP-held reserves.

The policy rate series is an explicitly reconstructed month-end series based on official effective-date policy-rate changes, not a directly downloaded monthly series. Source URLs and effective dates are retained where available. Revisions, provisional figures, period corrections and other metadata are preserved where documented.

All data are credited to their originating institutions. Project cleaning, transformations, derived statistics and interpretations are independently produced; this project is not an official World Bank, ILO or SBP product. Check the [World Bank data licensing terms](https://datacatalog.worldbank.org/public-licenses) and the applicable source-specific terms before redistribution. Do not apply a code license to third-party data automatically. Original source workbooks and PDFs are not needed to run the dashboard using the prepared CSVs and should not be uploaded indiscriminately.

## Research methodology

**Research question:** How did Pakistan's real GDP growth, consumer-price inflation and modeled unemployment evolve from 2000 to 2025, and what associations are observable between these annual rates?

- Use annual observations only for the research analysis; monthly and annual frequencies are not pooled.
- Validate numeric values, reporting periods, source codes and duplicate observation keys.
- Preserve missing observations without imputation.
- Compute means, medians, minima, maxima and sample standard deviations.
- Compute a five-year rolling mean and sample standard deviation of real GDP growth only for complete consecutive five-year windows.
- Compute Pearson correlations for matched observations of each pair of annual indicators.
- Compare year-over-year changes in percentage points for rates, relative percentage change for positive-base level series, and changes in USD millions for trade balance.
- Calculate export coverage as merchandise exports divided by merchandise imports, multiplied by 100.
- For indexed international nominal GDP comparisons, divide by the common selected base-year observation and multiply by 100. This is not a real-growth or purchasing-power index.

### Key descriptive results

Annual study period: 2000–2025; 26 matched observations.

| Indicator | Mean (%) | Median (%) | Sample SD (percentage points) | Minimum (%) | Maximum (%) |
|---|---:|---:|---:|---:|---:|
| Real GDP growth | 3.965 | 4.167 | 2.165 | -1.274 | 7.831 |
| CPI inflation | 9.277 | 7.807 | 6.495 | 2.529 | 30.768 |
| Modeled unemployment | 2.585 | 2.056 | 2.147 | 0.398 | 6.338 |

In the 2021–2025 five-year window, real GDP growth averaged **3.538%**, with sample standard deviation of **2.634 percentage points**.

| Indicator pair | Pearson r | Matched years |
|---|---:|---:|
| GDP growth and inflation | -0.480 | 26 |
| GDP growth and unemployment | -0.256 | 26 |
| Inflation and unemployment | +0.239 | 26 |

Inflation exhibited greater absolute variability in annual percentage rates than real GDP growth over the study period. GDP growth and inflation had a moderate negative linear association; the other two associations were weak using the project's descriptive classification. These results are not causal effects, formal hypothesis tests or forecasts.

### Limitations

- Only 26 annual observations are available for the research question; time dependence, omitted variables, shared shocks, structural breaks and data revisions may affect associations.
- A correlation between GDP growth and the unemployment rate level is not a formal test of Okun's law.
- Year-over-year comparisons use the corresponding prior reporting period. Different indicator reporting periods need not coincide.
- Nominal GDP and GDP per capita are affected by prices and exchange rates and should not be interpreted as real or purchasing-power measures.
- Missing international observations remain missing; provisional and revised official statistics may later change.
- The dashboard is descriptive and not a forecasting model, policy recommendation or official statistics release.

## Technology stack

- Python
- pandas — data preparation, validation and statistical analysis
- Plotly — interactive visualization
- Streamlit — dashboard interface and CSV downloads
- Requests — API data acquisition
- openpyxl and xlrd — source Excel workbook processing

The package versions in `requirements.txt` were recorded in the successful local quality audit. Use a compatible Python version, ideally the same one used to validate the dashboard; check `python --version` before deploying.

## Run locally

From the main project directory in an active Python environment:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app_v3.py
```

The app requires the following prepared inputs at their original relative paths:

- `data/processed/master_economic_data.csv`
- `data/raw/global_economic_data.csv`

The research page also imports `advanced_analysis.py` from the main project directory. The optional custom theme lives at `.streamlit/config.toml`.

### Reproduce the research and audit results

```bash
python advanced_analysis.py
python project_quality_audit.py
```

These scripts write the following files:

- `data/analysis/annual_macro_analysis.csv`
- `data/analysis/annual_macro_statistics.csv`
- `data/analysis/annual_macro_correlations.csv`
- `data/analysis/quality_audit.txt`

The successful local audit of the December 2026 snapshot returned **0 failed checks and 0 checks requiring review**. The audit checks internal consistency, including the cross-dataset Pakistan annual values, trade arithmetic and reproducibility of analytical outputs. It does not replace source verification or complete manual browser testing.

## Main project structure

```text
Global Economic Monitor/
├── .streamlit/
│   └── config.toml
├── app_v3.py
├── advanced_analysis.py
├── project_quality_audit.py
├── requirements.txt
├── README.md
├── .gitignore
└── data/
    ├── raw/
    │   └── global_economic_data.csv
    ├── processed/
    │   └── master_economic_data.csv
    └── analysis/
        ├── annual_macro_analysis.csv
        ├── annual_macro_statistics.csv
        ├── annual_macro_correlations.csv
        └── quality_audit.txt
```

This diagram shows the core dashboard and reproducibility files, not every development script or source file. Earlier application versions and acquisition/cleaning scripts can be retained locally without changing the deployment entrypoint.

## Deployment and future development

The intended public entrypoint is `app_v3.py`. Public deployment is pending repository preparation, source-term review and browser quality checks. For Streamlit Community Cloud, keep the dependency file and theme configuration at the appropriate repository paths, and select a compatible Python version.

Potential future enhancements include scheduled data updates with retrieval timestamps, additional real and purchasing-power indicators, time-series robustness checks and formal econometric analysis. These are not claimed as implemented.

## Acknowledgments

World Bank, International Labour Organization and State Bank of Pakistan for their data and published documentation. The project's independent interpretations and calculations do not imply endorsement by these institutions.


## Deployment and Quality Assurance

The Global Economic Monitor Version 3 was successfully
deployed to Streamlit Community Cloud in December 2026.

**Application URL:** https://global-economic-monitor.streamlit.app/

**Access status:** Private deployment; public release pending.

### Quality assurance results

- Automated data quality audit: 0 failed checks and 0 checks requiring review.
- Desktop functionality: All six dashboard sections tested successfully.
- Interactive filters, charts and CSV downloads: Successfully tested.
- Mobile responsiveness: Tested using Chrome mobile device simulation.
- Source attribution and research limitations: Reviewed.

All seven planned manual quality assurance stages were completed.
These results do not constitute independent certification of source
data accuracy.

Public data-sharing permissions remain under review.

## Dashboard Preview

### Pakistan Economic Overview

![Economic Overview](screenshots/01_overview.png)

### Pakistan Indicator Explorer

![Pakistan Indicators](screenshots/02_pakistan_indicators.png)

### External Sector Analysis

![External Sector](screenshots/03_external_sector.png)

### International Economic Comparison

![International Comparison](screenshots/04_international_comparison.png)

### Economic Research and Analysis

![Economic Research](screenshots/05_economic_research.png)

### Macroeconomic Correlation Analysis

![Correlation Analysis](screenshots/06_correlation_analysis.png)

### Data, Sources and Methodology

![Data and Methodology](screenshots/07_data_methodology.png)

### Mobile Responsiveness

![Mobile Dashboard](screenshots/08_mobile_view.png)

## Quality Assurance Documentation

[View the complete Quality Assurance Report](QA_REPORT.md)