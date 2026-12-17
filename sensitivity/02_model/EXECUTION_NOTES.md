# Execution and numerical verification

The initial design contained 51 regional fits. The squared-GDP omission was
added in all three regions following the reference-method comparison before
numerical results were inspected, giving 54 configurations. All model fits
completed successfully.

The initial process exited with a parsing error after saving its last model:
the script file had been edited while its already parsed main function was
running. This was a process-level script-stream error, not a failed fitted
model. The frozen complete entry point was subsequently run without editing
into `results_verified`. It completed all 54 configurations with exit code zero.

`verify_results.py` compares both executions, including selected terms,
coefficients and fitted values. Maximum numerical differences were zero.
An exhaustive assignment check, separate from the summarizer's dynamic
programming algorithm, verifies the 162 run-by-tolerance event matches,
one-to-one constraints and minimum total date distance. Results are in
`summary/independent_qa.json` and `summary/repeat_comparison.csv`.

The second model execution is a technical verification of the same settings
and seed, not an additional sensitivity design or a best-run selection.
Per-model logs, warnings, metadata, coefficients and R session information
are retained. Duplicate top-level console logs are omitted from this package.

The policy-matching input check initially found a discrepancy between the
historical 119-row table and uniform ETS eligibility. The discrepancy was the
Jiangsu 2015 record; the score was not changed. Both the historical denominator
comparison and the 118-row operating-eligibility comparison remain available.
This investigation is described in `../03_matching/DESIGN.md` and
`../03_matching/jiangsu_ETS_scope.md`.
