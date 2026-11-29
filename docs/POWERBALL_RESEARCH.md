# Powerball Research Laboratory

Run `streamlit run app.py` and select **Powerball Research** in the sidebar.
Choose **Local SQLite archive** to read the existing database directly (2010 onward), or **Upload historical CSV**. Missing or invalid archives are reported without modifying them. Import the historical CSV with columns `draw_date,n1,n2,n3,n4,n5,n6,multiplier`. The multiplier is optional for this research page; the file is not persisted or committed. The original archive remains unchanged.

## Statistical scope
- Three drawing eras: 59/39 before 2012-01-18, 59/35 through 2015-10-06, 69/26 from 2015-10-07.
- Filter by era and dates; reject duplicate dates and invalid ball ranges.
- Compare frequencies with uniform expected counts; examine odd counts, pairs and sums.
- Exact match probabilities and independent-draw cumulative probabilities.
- Reproducible Monte Carlo global frequency tests with sampling without replacement for white balls.
- Historical combination audit with expected counts.

## Development backlog
1. SQLite archive adapter and CSV source selector implemented; verify in CI and browser.
2. Add gaps, overlap, correlations and temporal tests with multiplicity corrections.
3. Add held-out and walk-forward model evaluation against uniform random baselines, without claims of predictive advantage.
4. Add exportable research reports and natural-language statistical queries.
5. Exercise browser UI, test empty datasets, large imports and date filters.

Run core tests with `python -m unittest test_powerball_research`. Historical findings do not alter fair independent draw probabilities. No wagering recommendations or automated betting.

## Association Lab (PB-03)
White-white and white-red heatmaps show observed counts, standardized deviations from the era-specific null and descriptive binary Pearson coefficients. Pair occurrence probabilities are 20/[N(N-1)] and 5/(NM), respectively. Exact probability-ordered binomial tests and Holm-adjusted p-values control family-wise error within a selected family and fixed window. Repeated exploration requires additional correction. Undefined correlations are blank. Extreme p-values can underflow floating-point precision. Export the pair table as CSV.

## Temporal Lab (PB-04)
Uses the regular drawing schedule (Wednesday/Saturday; Monday added August 23, 2021) to break sequences at missing or off-schedule records. White-ball overlap expectations use the hypergeometric distribution. Seeded Monte Carlo tests simulate full consecutive segments, while repeated red balls use a two-sided exact binomial test. Completed recurrence intervals exclude segment boundaries and are compared descriptively with the uncensored geometric mean; finite-window selection biases completed intervals. No predictive claims or automatic wagering. Tests across repeated windows and ball choices require additional multiplicity correction.
