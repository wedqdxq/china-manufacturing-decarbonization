# Model specifications and break retention

## Baseline

The dependent variable is log manufacturing carbon intensity. Each regional model includes province and year fixed effects, province-specific linear trends and controls for log GDP per capita, log population, log industrial structure, log energy structure, log energy intensity and the square of log total GDP.

[run_models.R](run_models.R) selects province-specific step indicators using `getspanel::isatpanel` with `fesis = TRUE`, `ar = 0`, a maximum block size of 20 and a baseline selection threshold of 0.05. Each fit uses seed 20261120 and the [province order](inputs/province_levels.csv) within its region. The script repeats indicator selection for every specification and records both positive and negative steps.

## Alternative specifications

| Specification | Change from the baseline |
| --- | --- |
| `alpha_0001`, `alpha_001`, `alpha_010` | Set the selection threshold to 0.001, 0.01 or 0.10, respectively. |
| `with_iis` | Select impulse indicators jointly with steps. Only steps enter the break count. |
| `no_province_trend` | Omit province-specific linear trends. |
| `no_energy_intensity` | Omit log energy intensity. |
| `no_gdp_squared` | Omit the square of log total GDP. |
| `leave_one_out` | Omit one province at a time and refit its regional baseline model. |

The selection threshold governs which indicators enter the model. The reported coefficient standard errors do not account for indicator selection.

## Comparing dates and magnitudes

Each downward step is paired with at most one baseline downward step in the same province. Matching maximises the number of pairs and then minimises their total absolute difference in years. The comparison uses exact dates and tolerances of one and two years. These tolerances define matching windows and carry no confidence level.

The separate measure `science_exists_pm2` counts any downward step within two years, allowing a single step to match multiple baseline dates. For a negative coefficient β, the reduction in carbon intensity is 100 × (1 − exp(β)) per cent. Differences in magnitude are calculated only for paired breaks and reported in percentage points.

In each leave-one-out fit, the denominator comprises baseline breaks in the remaining provinces of that region. Across the 30 fits, 188 of 237 eligible comparisons retain a break within two years. The [summary](summary/loo_summary.json) reports both the pooled fraction and the mean of the 30 individual fractions.
