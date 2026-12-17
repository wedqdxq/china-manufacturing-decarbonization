# Policy matching sensitivity design

Fixed before calculating this run on 27 November 2026. This is a new sensitivity analysis, not a replacement of historical results.

The 1,004 frozen policy events, 24 negative breaks and their magnitudes, all scores, adoption and tightening flags remain fixed. Five inclusive windows use policy year minus break year: [-1,0], [-2,0] (baseline), [-3,0], [-2,+2], and [-3,+3]. The final two reproduce the fixed-window geometry in the Science reference code; unlike the first three they admit policy events after the detected break and address timing ambiguity, not evidence that later policies caused earlier changes. Statistical break-date confidence intervals are not reconstructed here.

Apply the same operational ETS eligibility gate to every candidate across all windows. Retain only province-years for which a local compliance pilot was operating; policy preparation is insufficient. This is a province-year scope check, not plant-level exposure verification. The candidate universe is checked explicitly; unrelated national-market years must not inherit this rule automatically. Other tool events retain the frozen automatic classification. This run does not claim independent validation of every policy record.

Cross each window with two treatments of the unresolved Inner Mongolia 2017 broad-financial-support event: E0 preserves its historical exclusion; E1 includes the event with its unchanged score. E0 is a comparison scenario, not a claim that the exclusion has been scientifically resolved. Apply the decision to that province-tool-policy-year everywhere it appears, not merely to the 2017 break.

In all scenarios allocate each break's signed magnitude in proportion to retained event scores, with the same retained set in numerator and denominator. No score edits, equal-weight allocation or alternative selection algorithms are introduced. The baseline denominator correction is reported separately from window sensitivity. Multiple events of the same tool are retained as separate event-year rows, then summed for break-tool totals. A policy event may match multiple nearby breaks as in the historical implementation; allocations across breaks are not an additive national emissions quantity.

Report candidate and retained counts; matched-break and unique tool counts; break-tool and pair co-occurrence incidence; episode-wise tool-set Jaccard versus the same-eligibility [-2,0] baseline; unmatched-to-matched transitions; allocation closure; and tool-level descriptive magnitudes and rankings. Set Jaccard to missing when both portfolios are empty and report the comparison denominator. Report zero when only one is empty.

For continuity with the historical Fig. 4 audit, one tool statistic averages absolute event-year allocations within province then across observed provinces. Also report a separate statistic that sums same-tool allocations within break before the within-province and between-province averages. Distinguish these denominators, and do not interpret either ranking as a standalone causal effect ranking.

No sensitivity results are discarded for disagreement with the baseline. The analysis can establish dependence on these choices; it cannot validate the scoring, remove confounding, or estimate policy-specific counterfactual effects.

## Input audit amendment before completed scenario analysis

The first membership assertion failed because the historical 119 rows also retained a Jiangsu 2015 ETS event matched to the 2017 break. Jiangsu was not an operating compliance ETS pilot in 2015. Applying the uniform operational eligibility criterion therefore produces 118 baseline event-year rows, rather than 119. The original criterion and all windows remain unchanged. The script now asserts that this one explicitly identified row is the only historical membership difference; it reports the historical 119-row denominator correction separately from the additional ETS-scope change. This does not silently replace the manuscript or change its scoring. See `../02_model/EXECUTION_NOTES.md`, `jiangsu_ETS_scope.md`, and the two separate arithmetic-comparison outputs.
