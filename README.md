# Policy instruments and manufacturing decarbonization in China

This repository contains the data and code for analysing changes in manufacturing carbon intensity in 30 Chinese provinces from 2000 to 2022. The analysis identifies downward breaks in provincial carbon intensity and examines which of 14 policy instruments were adopted or strengthened around each break.

## Data and results

| Analysis | Data and code | Supplementary Information |
| --- | --- | --- |
| Policy frequency, stringency and break dates | [Data workbook](data/Policy_frequency_stringency_and_breaks.xlsx) and [summary tables](supplementary/) | Tables 10–11 and Fig. 1 |
| Break detection and sensitivity to model specification | [Provincial panels, R models and estimates](sensitivity/02_model/) | Tables 13–14 and Fig. 2 |
| Policy matching and allocation of changes in carbon intensity | [Policy events, matching rules and results](sensitivity/03_matching/) | Tables 15–16 and Fig. 3 |
| Fitted paths with selected breaks removed | [Coefficients, fitted values and comparisons](sensitivity/04_counterfactual/) | Section 8.4 |

The scripts start from prepared provincial data and coded policy records. The original emissions grids, policy texts and scripts for grid processing, text classification and scoring are outside the scope of this repository. See [Data sources and terms of use](DATA_AND_CODE_USE.md) for coverage and sources.

## Reproducing the analyses

Use Python 3.12. Run the commands below from the repository root in a working copy. They regenerate the tables and figures from the supplied estimates and overwrite the corresponding output files.

```sh
python -m pip install -r requirements.txt
python supplementary/regenerate_from_tables.py
python sensitivity/02_model/summarize_models.py
python sensitivity/02_model/verify_results.py
python sensitivity/03_matching/run_matching_sensitivity.py
python sensitivity/04_counterfactual/reconstruct_comparisons.py
python sensitivity/05_build/regenerate_sensitivity_figures.py
```

To refit the 54 model configurations, install R 4.5.2 with `getspanel` 0.2.1 and `gets` 0.38 and run the following command before `summarize_models.py`.

```sh
Rscript --vanilla sensitivity/02_model/run_models.R
```

The [model documentation](sensitivity/02_model/) describes the inputs, model specifications and comparison with a second set of estimates. The [sensitivity analyses](sensitivity/) cover the selection of break dates, the timing of policy events and the definition of the fitted comparison path.

## Interpreting the results

The baseline models identify 24 downward breaks in 17 provinces. The original matching table contains 119 links between policy events and 22 breaks. Requiring a local emissions trading scheme to be in operation removes [one reporting measure in Jiangsu](sensitivity/03_matching/jiangsu_ETS_scope.md), leaving 118 links to the same 22 breaks. The [matching analysis](sensitivity/03_matching/DESIGN.md) distinguishes this change in eligibility from the correction to the allocation denominator.

A match indicates that a policy event occurred in the same province within the specified time window. The policy allocations describe how the estimated change is divided among those events. They do not identify the causal effect of an individual instrument.

[File sizes and SHA-256 checksums](FILE_MANIFEST.csv) cover the analysis files. [Reproduction checks](REPRODUCTION_CHECKS.json) report the numerical comparisons.
