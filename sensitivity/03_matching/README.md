# Policy matching sensitivity

Run `python run_matching_sensitivity.py --output-dir results` from this directory,
or use its path from the package root. Only the Python standard library is required.
`matching_core.py` contains the matching and allocation functions. Inputs and
outputs are local to this component.

The design fixes 1,004 policy events, 24 downward breaks and the recorded scores.
Five windows use policy year minus break year: [-1,0], [-2,0], [-3,0], [-2,+2]
and [-3,+3]. E0 excludes the unresolved Inner Mongolia 2017 broad-financial-support
event; E1 includes it without changing its score. This decision applies wherever
the same event enters a window. It can therefore affect more than one break.

For E0, the five windows retain 82/118/182/195/300 links and match
22/22/24/24/24 breaks. For E1, they retain 83/119/183/197/302 links and match
23/23/24/24/24 breaks. The symmetric windows admit later policy events and
address timing ambiguity; they do not show that later policies caused earlier
emission changes. Longer windows mechanically add candidates, so 24/24 matched
breaks is not an independent validation result.

## Separate comparisons

1. `historical_denominator_comparison.csv` fixes the historical 119-row membership
   and recomputes allocations with the same retained set in numerator and
   denominator. Twenty-two allocated rows change, by at most 5.467248 percentage
   points. This arithmetic correction is not a window sensitivity test.
2. `ETS_scope_comparison.csv` applies uniform operating eligibility and excludes
   the Jiangsu 2015 reporting/preparation record. The resulting [-2,0] E0
   baseline has 118 links, 22 breaks and 108 distinct break–tool pairs.
3. Window comparisons use the [-2,0] baseline within the same eligibility scenario.

The ETS candidate universe contains 14 province-year combinations, explicitly
covered by `inputs/ets_eligibility.csv`. Other event labels and scores are held
fixed, not independently recoded. See `jiangsu_ETS_scope.md` for the eligibility
distinction and official sources.

## Output definitions

- `scenario_summary.csv`: 10 scenarios and their counts, membership changes,
  Jaccard statistics and allocation-closure errors.
- `episode_comparison.csv`: 240 scenario–break rows. Jaccard is missing if both
  tool sets are empty and zero if only one is empty; its denominator is reported.
- `allocated_events.csv`: event-year allocations in every scenario.
- `tool_allocation_summary.csv`: event means and two distinct province-weighted
  summaries. The event convention averages event rows within province and then
  across provinces. The episode-total convention first sums rows for the same
  tool and break. They are not interchangeable independent causal effects.
- `cooccurrence_pairs.csv`: the number of breaks containing each pair of tools.
- `candidate_decisions.csv`: all candidates, eligibility decisions and reasons.
- `run_manifest.json`: input, code and output hashes and numerical checks.

All matched allocations close by construction. A policy event may match more
than one nearby break, so allocations across breaks are not additive national
emission reductions. The Inner Mongolia exclusion remains unresolved and is
reported through both scenarios. Full policy texts are not redistributed.
