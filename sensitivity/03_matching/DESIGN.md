# Matching and allocation rules

## Timing and eligibility

For each break, the candidate set comprises events in the same province whose policy year minus break year falls within the [specified window](README.md), including both endpoints. The baseline spans the break year and the two preceding years. The symmetric windows also admit later policies to assess sensitivity to dating. Such matches cannot establish that a later policy caused an earlier change.

The [ETS eligibility table](inputs/ets_eligibility.csv) covers all 14 candidate province–year combinations. An emissions trading event qualifies if a local compliance scheme operated in the province that year. This criterion does not establish exposure at the plant level. E0 and E1 differ only in their treatment of the 2017 broad financial support event in Inner Mongolia. Scores, adoption and tightening indicators, break dates and estimated changes remain fixed across scenarios.

## Allocation within a break

For each matched break, the share assigned to an event equals its recorded score divided by the sum of scores for all eligible events at that break. Multiplying this share by the signed change in carbon intensity gives the allocation in percentage points. Separate years of the same instrument enter separately. The allocations sum to the estimated change for each matched break. An event can match more than one break, so summing allocations across breaks would double-count some events.

Two comparisons separate the effects of changing the denominator and changing eligibility.

1. [Denominator correction](results/historical_denominator_comparison.csv). The original denominator included scores for excluded events at seven breaks. Recalculating shares over the 119 retained links changes 22 allocations, with a maximum absolute difference of 5.467248 percentage points.
2. [ETS eligibility](results/ETS_scope_comparison.csv). Applying the operating-scheme criterion to those links removes the [2015 Jiangsu reporting measure](jiangsu_ETS_scope.md) associated with the 2017 break. Recalculating the shares leaves 118 links across the same 22 breaks.

## Portfolio comparisons

Within each eligibility scenario, the reference window is B2. For each break, the Jaccard index equals the number of instruments common to both portfolios divided by the number in their union. It is zero when only one portfolio is empty and undefined when both are empty. Averages exclude undefined values.

The event-level summary averages absolute allocations within each province, then across provinces with observations. The break-level summary first sums allocations for the same instrument at the same break, then averages over breaks within a province and across provinces. The two summaries differ when several years of the same instrument match a single break. Both describe the allocation of a fitted change among co-occurring policies.
