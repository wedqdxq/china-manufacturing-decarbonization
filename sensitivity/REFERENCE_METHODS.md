# Reference methods and local adaptations

Stechemesser et al., *Climate policies that achieved major emission reductions*,
*Science* **385**, 884–892 (2024), https://doi.org/10.1126/science.adl6547.
Public code v4: https://doi.org/10.5281/zenodo.12773811.
Supplement: https://www.science.org/doi/suppl/10.1126/science.adl6547/suppl_file/science.adl6547_sm.pdf.

| Reference analysis | Implementation in this package |
| --- | --- |
| SI section 7.2; code 08: selection thresholds and IIS | Thresholds 0.001 and 0.01, plus IIS; 0.05 remains the local baseline and 0.10 is an additional permissive diagnostic |
| SI section 7.3; codes 13–14: alternative controls | Removal of the squared log total GDP term; removal of province trends and energy intensity are additional local diagnostics |
| SI section 7.5; code 16: leave-one-country-out estimation | Leave out each province from its own regional sample, preserving the original factor order |
| SI section 7.6; functions 00 and code 03: symmetric policy windows | Local one-sided windows [-1,0], [-2,0], [-3,0], and symmetric [-2,+2], [-3,+3] comparisons |
| Reference fitted comparison; functions.R line 207 | Event-specific fitted path obtained by subtracting the selected negative step coefficient after its onset |

The reference country's existence-of-a-break-within-two-years metric is reported
separately from the primary maximum-cardinality one-to-one matching used here.
For leave-one-out tests, baseline events in the omitted province are excluded
from the denominator. Tolerances of zero, one and two years are descriptive
matching rules, not confidence intervals.

The local model uses a manufacturing-share-weighted provincial CO2 indicator,
not the reference study's global sectoral CO2 outcome. Province-trend and
energy-intensity exclusions are not replicas of continent-by-year effects or
alternative emissions inventories. Separate regional estimation already
contains within-region year effects.

The following reference analyses are not implemented here: adaptive or threshold
LASSO; omitted-confounder sensitivity using partial R-squared; policy-informed
candidate-step saturation; generalized synthetic control; alternative GHG
outcomes; and policy windows based on estimated break-date intervals. The
symmetric [-1,+1] window is also not part of the supplied matching design.
These require separate choices about treatment, control pools, covariates,
multiple events and pre-treatment coverage.

The reference study uses externally validated CAPMF scores. Reproducing this
study's text-based scoring rules does not transfer that validation to the local
policy corpus. Neither breakpoint retention nor temporal policy matching
resolves measurement error, unobserved confounding or policy-specific causal
identification.
