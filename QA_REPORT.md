# Global Economic Monitor — Quality Assurance Report

| Report information | Details |
| --- | --- |
| Project | Global Economic Monitor |
| Project owner | Syed Muhammad Quanain, Economics graduate |
| Version | 3 |
| Assessment date | 27 December 2026 |
| Environment | Streamlit Community Cloud; Python 3.14 |
| Deployment | https://global-economic-monitor.streamlit.app/ |
| Visibility at assessment | Private |
| Documentation commit | `b0a7e5f` (README update) |

## 1. Purpose and scope

The assessment evaluated the internal consistency checks, visible rendering, navigation, interactive filters, charts, data tables, CSV downloads and simulated mobile layout of the Global Economic Monitor. Version 3 is an independent economic research and data analytics portfolio project using World Bank and State Bank of Pakistan datasets. The assessment is a project-level quality check, not independent certification of source data or economic estimates.

## 2. Executive summary

| Assessment area | Recorded outcome |
| --- | --- |
| Automated local data audit | 0 failed checks; 0 checks requiring review |
| Manual dashboard QA | All 7 planned stages completed; no blocking functional errors reported |
| Cloud deployment | Successful; dashboard loaded in the owner's browser |
| Mobile layout | Simulated mobile layout and sidebar navigation tested |
| Public accessibility | Not tested; app remained private |
| Public redistribution review | Pending; SBP terms require clarification and dataset-specific World Bank terms should be checked |

## 3. Automated quality assurance

The owner executed `project_quality_audit.py` in the local project environment. The terminal output recorded zero failed checks and zero checks requiring review. The script also reported that the analysis correlation CSV agreed with recomputation, that no input dataset was modified, and that the audit report was saved to `data/analysis/quality_audit.txt` locally.

The automated audit does not establish the accuracy of the original source publications and does not replace browser testing. This report does not reproduce or independently rerun the audit.

## 4. Manual quality assurance results

| Test ID | Area | Checks and evidence | Outcome |
| --- | --- | --- | --- |
| QA-01 | Economic overview | Screenshots showed annual and monthly cards, source attribution, reporting periods, units and economic context. | Pass — screenshot review |
| QA-02 | Pakistan Indicator Explorer | Inflation chart, underlying data and 26 observations visible; owner confirmed indicator switching, date filtering and working CSV download. | Pass — screenshots and owner confirmation |
| QA-03 | External sector | Exports/imports chart, negative trade balance bars, coverage metric, source labels and table visible; owner confirmed date filtering and CSV download. | Pass — screenshots and owner confirmation |
| QA-04 | International comparison | Owner confirmed indicator and economy selection, date filtering, actual/indexed comparisons and applicable download tests worked. | Pass — owner confirmation |
| QA-05 | Economic research | Owner confirmed the expected research summary, statistical displays, correlation selector, downloadable results and visible research limitations worked. | Pass — owner confirmation |
| QA-06 | Data and methodology | Owner reported that the coverage summary, source documentation and all dashboard sections were working. | Pass — owner confirmation |
| QA-07 | Mobile responsiveness | Simulated mobile overview and exchange-rate chart showed readable layout; owner confirmed collapsible sidebar navigation worked. | Pass — screenshots and owner confirmation |

## 5. Selected numerical consistency observations

The December 2026 snapshot and owner-provided screenshots showed the following values. These are recorded project outputs, not a separate verification against live source releases.

| Indicator | Displayed value | Reporting period |
| --- | --- | --- |
| Real GDP growth | 3.74% | 2025 |
| Consumer-price inflation | 3.55% | 2025 |
| Unemployment | 5.42% | 2025 |
| Merchandise exports | USD 2.82 billion | November 2026 |
| Merchandise imports | USD 6.05 billion | November 2026 |
| Merchandise trade balance | -USD 3.23 billion | November 2026 |
| Export coverage of imports | 46.7% | November 2026 |

The trade balance agrees with the difference between displayed export and import values. The coverage ratio estimated from rounded displayed values is approximately 46.6%; the reported 46.7% is consistent within rounding, but the underlying exact values were not independently inspected here.

The project previously reported 1,883 domestic observations across 12 indicators and 1,290 international observations across 10 economies (including Pakistan and the World aggregate). These counts overlap and should not be summed as independent observations. The research section used 26 matched annual observations for 2000–2025; its five-year mean GDP growth was 3.54%, its five-year sample standard deviation was 2.63 percentage points, and the reported Pearson correlations were -0.480 (growth/inflation), -0.256 (growth/unemployment) and +0.239 (inflation/unemployment).

## 6. Research and methodological safeguards

- Annual and monthly reporting periods are distinguished.
- Data sources, indicators, units and reporting periods are identified.
- Correlations are descriptive and do not establish causality.
- The growth–unemployment correlation is not presented as a formal test of Okun's law.
- Missing research-series observations are not imputed.
- Small samples, time dependence, omitted variables, common shocks, revisions and measurement differences are acknowledged.

## 7. Limitations and remaining release checks

- Manual results are based on screenshots and the project owner's reported tests. They were not independently repeated by a third-party reviewer.
- Mobile testing used Chrome device simulation; physical-device, cross-browser and formal accessibility testing are not documented.
- Full CSV contents, every possible filter combination, and all original source releases were not independently verified in this review.
- No formal performance, load, penetration or security audit was performed.
- Public anonymous access was not verified because the deployed application was private.
- Confirm dataset-specific redistribution permissions and attribution before a public release, including the SBP data-sharing question left pending by the owner.
- Recheck the deployed app after significant changes to dependencies, datasets or application code.

## 8. Assessment conclusion

Version 3 passed the planned local automated audit and the seven manual QA stages as recorded above. The available evidence supports successful private cloud operation of the dashboard and its main interactive features. No blocking functional defects were reported during the assessment. Public release readiness is conditional on the outstanding data-sharing review, public access verification and any additional testing the owner elects to perform.
