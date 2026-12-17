# New breakpoint model sensitivity analyses

This folder contains sensitivity analyses on fixed regional model inputs. Read `PROTOCOL.md` for the design and its documented amendment.

## Reproduction

From this folder, using an R environment with **R 4.5.2, getspanel 0.2.1, gets 0.38**, run:

```text
Rscript --vanilla run_models.R
python summarize_models.py
```

R libraries must already be installed and discoverable in the calling environment. Neither script installs packages, downloads data, sources outside scripts or writes to original files. `run_models.R` writes to `results` beside itself by default; `--input-dir PATH --output-dir PATH` may be supplied. The summary script reads the local `results` directory. Running again replaces corresponding result files, so keep this dated folder or copy it before a new experiment. `--only SPEC` selects a single prespecified model, rather than a data-dependent alternative.

The supplied `inputs` folder contains 690 prepared province-year records (2000–2022) across three CSVs and the historical province factor ordering. It is sufficient for model fitting but does not replace the upstream emission-inventory and macroeconomic-data construction. The study-specific western group intentionally contains Jilin and Heilongjiang. No regrouping is performed. `historical_baseline` contains the previous portable baseline exports for numerical QA.

## Outputs and interpretation

- `results/<region>/<spec or loo_index>/` contains the complete fitted RDS, coefficient/step/IIS/fitted-value CSVs, formula and metadata, input hashes, package session information and log for every planned run.
- `summary/specification_summary.csv` aggregates the three regional fits per specification. It reports all newly detected downward steps as well as retention of the 24 baseline downward breaks.
- `summary/event_matches.csv` gives the selected one-to-one baseline/alternative event pair at each date tolerance, both magnitudes and their signed difference. A ±2-year match is descriptive and is **not** an estimated date confidence interval.
- `summary/event_retention.csv` lists all baseline-event eligibility and retention decisions per run, including failures to retain. The separate `science_exists_pm2` allows any same-province event within two years; unlike the primary one-to-one metric, it can reuse a candidate.
- `summary/loo_runs.csv` evaluates each leave-one-province-out run only against baseline events in retained provinces of that same region. No events from the omitted province enter its denominator, and the other two regions are not artificially counted as automatic successes.
- `summary/loo_event_retention.csv` reports how often each baseline break was retained across deletions of other provinces in its region. These deletion runs are correlated diagnostic perturbations, not independent replications or inferential probabilities.
- `summary/baseline_qa.csv`, `checks.json` and `input_manifest.json` record verification and input hashes.

The timing matching uses maximum cardinality, then minimum sum of absolute year differences, with deterministic tie handling. It respects province identity, negative coefficient direction and one-to-one pairing. At a given tolerance, the method does not match by magnitude, so the magnitude comparison is not optimized to look stable. Mean absolute magnitude changes are conditional on retained matches; a missing break is not assigned a fabricated zero magnitude. Report retention alongside these magnitude summaries.

IIS checks fit impulse indicators **together with** permanent province-specific step indicators. Step counts do not include impulses. Selection thresholds, trend removal and control removal can change the whole selected model; event sets need not be nested across thresholds. The alpha=0.10 case is a permissive stress test, not a proposed new preferred specification. Conventional standard errors in the raw exports are not post-selection-adjusted uncertainty estimates.

Source inspiration is Stechemesser et al., Science (2024), DOI 10.1126/science.adl6547, public code v4 at https://zenodo.org/records/12773811. Scripts 08 and 16 motivate threshold/IIS and leave-one-out checks. Omitting the squared GDP term also follows the reference sensitivity design; the local energy-intensity and province-trend exclusions are explicitly local diagnostics. This is an adaptation to the Chinese province-level carbon-intensity model, not a replication of the Science global CO2 model. No evidence of causal policy attribution follows automatically from a stable breakpoint set.

## Scope of environment validation

These runs use the installed current environment and record its packages. They do not claim recovery of the exact historical getspanel installation or successful installation on a clean machine. The R package list in each `sessionInfo.txt` records dependency versions actually used. Python summarization uses only the standard library. The original 51-run batch and the three source-driven GDP-squared checks were both retained; a fresh complete invocation performs the 54 planned fits in one run.

The complete 54-model entry point has also been executed unchanged into `results_verified/` with exit code 0. All coefficients and fitted values were identical to the initial analysis (maximum absolute difference 0). Independent exhaustive matching verified all 162 run-by-tolerance comparisons. See `EXECUTION_NOTES.md` for the initial process-level parsing error and its resolution; it occurred after all initial model outputs had been saved and was not hidden or treated as a model failure. `summary/independent_qa.json` contains the final checks. This verifies an existing installed environment, not a clean-machine installation.
