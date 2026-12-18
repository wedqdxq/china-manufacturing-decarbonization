# Methods adapted from Stechemesser et al. (2024)

Stechemesser, A. et al. [Climate policies that achieved major emission reductions](https://doi.org/10.1126/science.adl6547). *Science* **385**, 884–892 (2024). The section numbers below refer to the [supplementary materials](https://www.science.org/doi/suppl/10.1126/science.adl6547/suppl_file/science.adl6547_sm.pdf) and the script numbers to the [archived code, version 4](https://doi.org/10.5281/zenodo.12773811).

The provincial analysis uses log manufacturing carbon intensity as the outcome and estimates separate models for three regions of China. The reference study examines sectoral emissions across countries.

| Reference method | Provincial analysis |
| --- | --- |
| Selection thresholds and impulse indicators (Section 7.2, script 08) | Compare 0.001, 0.01 and 0.10 with the baseline threshold of 0.05. In a separate fit, select impulses jointly with steps. |
| Controls (Section 7.3, scripts 13–14) | Omit the squared log total GDP term. Two further specifications omit provincial trends or energy intensity. |
| Leave-one-country-out estimation (Section 7.5, script 16) | Exclude each province in turn and refit its regional model. |
| Timing of policy events (Section 7.6, scripts 00 and 03) | Compare symmetric windows of two and three years with windows that end in the break year. |
| Fitted comparison path (`functions.R`) | Subtract the selected step coefficient from the fitted log outcome from the break year onwards. |

The reference criterion counts a break as retained if any downward step occurs within two years. The [model summaries](02_model/summary/specification_summary.csv) report this measure alongside one-to-one matches, which prevent a single step from accounting for multiple baseline breaks.

These tests address sensitivity to specification and timing. They do not test the accuracy of the provincial text scores or the effect of unobserved confounding. The provincial analysis uses fixed time windows throughout.
