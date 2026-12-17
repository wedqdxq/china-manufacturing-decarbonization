# Provincial climate policy analysis

Code and prepared data accompanying the manuscript and Supplementary Information.
The package contains descriptive policy summaries, breakpoint model sensitivity
analyses, policy-matching sensitivity analyses and conditional fitted-path comparisons.
It reproduces these analysis stages from the included prepared inputs. It does not
reconstruct the emission inventories or classify and score the original policy texts.

## Contents

| Directory | Contents |
| --- | --- |
| `supplementary/` | Annual and province–instrument data; regeneration of Supplementary Tables 10–11 and Supplementary Fig. 1 |
| `sensitivity/02_model/` | Prepared regional model inputs, 54 fitted configurations, model-retention summaries and numerical verification |
| `sensitivity/03_matching/` | Fixed policy events and breaks, ETS eligibility decisions, 10 matching scenarios and allocation comparisons |
| `sensitivity/04_counterfactual/` | Comparison of event-specific, cumulative and historical finite-window fitted paths |
| `sensitivity/05_build/` | Regeneration of Supplementary Figs. 2–3 |
| `data/` | Workbook of policy frequency, stringency and verified breaks |

The workbook’s `Source manifest` sheet identifies each upstream file by the first
12 hexadecimal characters of its SHA-256 digest, prefixed with `s-`. The full
digest and source role are retained for provenance. Identifiers do not imply
that the upstream files are distributed here.

## Run the analyses

Python 3.12 and R 4.5.2 were used. Install the Python packages listed in
`requirements.txt`. For model fitting, install R packages `getspanel` 0.2.1 and
`gets` 0.38 with their dependencies. The recorded R environment is available in
each model's `sessionInfo.txt`; package installation on a fresh machine has not
been tested. No script installs packages or downloads inputs automatically.

Run these commands from the package root. Outputs are written beside the
corresponding scripts, replacing the included output files. Use a working copy
if retaining the supplied files for comparison.

```text
python -m pip install -r requirements.txt
python supplementary/regenerate_from_tables.py
python sensitivity/02_model/summarize_models.py
python sensitivity/02_model/verify_results.py
python sensitivity/03_matching/run_matching_sensitivity.py
python sensitivity/04_counterfactual/reconstruct_comparisons.py
python sensitivity/05_build/regenerate_sensitivity_figures.py
```

The commands above use the supplied model estimates and do not refit them.
For a complete model refit, run the following before the summarization commands:

```text
Rscript --vanilla sensitivity/02_model/run_models.R
```

The fitting script accepts `--input-dir PATH`, `--output-dir PATH` and
`--only SPEC`. Its default output directory is `sensitivity/02_model/results`.
The supplied `results_verified` directory contains a separate numerical repeat
of the same 54 configurations, used by `verify_results.py`; these repeats are
not additional independent scientific observations.

## Interpretation and provenance

The baseline has 690 province-years and 24 downward breaks. Matching analyses
use 1,004 recorded policy events. All 10 matching scenarios, including changes
in membership and failures to retain baseline events, are reported. The ETS
operating-eligibility scenario has 118 baseline links across 22 breaks; the
historical matching table has 119 links. These are distinct datasets and must
not be substituted without updating the corresponding results and figures.

The matching windows and conditional fitted paths do not independently identify
policy-specific causal effects. Model retention is sensitive to some choices.
See the component documentation for definitions, denominators and limitations.

Methodological reference: Stechemesser et al. *Science* **385**, 884–892 (2024),
https://doi.org/10.1126/science.adl6547. Reference code v4:
https://doi.org/10.5281/zenodo.12773811. The adaptations and tests outside this
package's scope are described in `sensitivity/REFERENCE_METHODS.md`.

`FILE_MANIFEST.csv` lists the delivered files and SHA-256 checksums. The
`REPRODUCTION_CHECKS.json` report records the package-level validation.
Data-use and licensing status are described in `DATA_AND_CODE_USE.md`.
