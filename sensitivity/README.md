# Sensitivity analyses

Section 8 of the Supplementary Methods examines how the results depend on the model specification, the dates used to match policy events and the definition of the comparison path. The [reference methods](REFERENCE_METHODS.md) describe the adaptations from Stechemesser et al. (2024).

## Break detection

The [regional models](02_model/) use 690 province–years. Of the 24 downward breaks in the baseline, 15 recur within two years when the selection threshold falls from 0.05 to 0.001. The [specification summaries](02_model/summary/specification_summary.csv) report retention and magnitude differences for each specification. Magnitude differences refer only to paired breaks.

## Policy matching

The [matching analysis](03_matching/) uses the same 1,004 policy events and 24 breaks throughout. It varies the time window and the treatment of one event in Inner Mongolia. The [scenario summaries](03_matching/results/scenario_summary.csv) report changes in the number of matches, the composition of each portfolio and the sum of allocations within a break.

## Fitted paths

[reconstruct_comparisons.py](04_counterfactual/reconstruct_comparisons.py) uses the saved coefficients and fitted log carbon intensities. Each comparison holds the other fitted terms fixed.

| Path | Terms removed from the fitted value |
| --- | --- |
| [Event-specific](04_counterfactual/results/event_specific_paths.csv) | The selected negative step from its onset. The series starts one year before the break and ends five years after it or in 2022, whichever comes first. |
| [Cumulative](04_counterfactual/results/cumulative_paths.csv) | All negative steps from their respective onset years onwards. |
| [Finite-window](04_counterfactual/results/cumulative_paths.csv) | Each negative step from its onset through the fifth year after it. |

The original figure displayed each affected province through two years after its last break. Within that range, the cumulative and finite-window paths differ for Hainan in 2016 and Qinghai in 2017 and 2018. The [comparison figure](04_counterfactual/results/comparison_definitions.pdf) illustrates the distinction. These paths isolate fitted step components. They cannot establish what emissions would have been in the absence of policy.

## Figures

[regenerate_sensitivity_figures.py](05_build/regenerate_sensitivity_figures.py) reads the model and matching summaries and writes [Supplementary Fig. 2](output/Supplementary_Figure_2_model_sensitivity.pdf) and [Supplementary Fig. 3](output/Supplementary_Figure_3_matching_sensitivity.pdf). See the [run instructions](../README.md#reproducing-the-analyses) for the order of execution.
