# Provincial break-detection models

The [regional input tables](inputs/) contain 690 observations for 30 provinces from 2000 to 2022. The analysis estimates eight specifications in each of three regions and refits the baseline once for each province omitted from its region. The [model specifications](PROTOCOL.md) describe the 54 fits and the rules for comparing dates.

## Running the analysis

To summarise the supplied estimates, run these commands from `sensitivity/02_model/` with Python 3.12. Both scripts use the standard library.

```sh
python summarize_models.py
python verify_results.py
```

To re-estimate the models, run `Rscript --vanilla run_models.R` before the Python commands. Estimation uses R 4.5.2, `getspanel` 0.2.1 and `gets` 0.38. Each fitting directory contains the formula, coefficient estimates, fitted values, selected indicators, log and R session information.

The R script reads `inputs/` and writes to `results/` by default. Use `--input-dir PATH` or `--output-dir PATH` to change these locations. The option `--only SPEC` selects a specification across regions, for example `--only no_gdp_squared`. The Python scripts read the default directories and expect all 54 fits. Use a working copy when replacing the supplied estimates.

## Reading the results

| File | Contents |
| --- | --- |
| [specification_summary.csv](summary/specification_summary.csv) | Retained breaks and change in estimated magnitudes by specification |
| [event_matches.csv](summary/event_matches.csv) and [event_retention.csv](summary/event_retention.csv) | Matched dates and retention of individual baseline breaks |
| [loo_runs.csv](summary/loo_runs.csv) and [loo_event_retention.csv](summary/loo_event_retention.csv) | Leave-one-province-out results by fit and by break |
| [baseline_qa.csv](summary/baseline_qa.csv) | Comparison with the [original coefficients and fitted values](historical_baseline/) |
| [repeat_comparison.csv](summary/repeat_comparison.csv) | Agreement between the two executions of each model |

The [numerical checks](EXECUTION_NOTES.md) cover both the fitted values and the matching of break dates.
