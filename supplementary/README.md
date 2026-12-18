# Policy frequency and stringency

Run `python supplementary/regenerate_from_tables.py` from the repository root after installing the [Python dependencies](../requirements.txt). The script generates Supplementary Tables 10–11 and Supplementary Fig. 1.

## Measurement and coverage

**Frequency.** A document contributes one occurrence for each instrument it contains. The 2007–2022 inventory contains 9,183 dated occurrences, or 306.10 per province over the period. Six documents with 16 undated records are excluded. Provincial averages include zero counts.

**Stringency.** For each instrument in each province, the script first averages scores within a year and then averages the observed annual means with equal weights. Years without observations are omitted. The 3,610 annual means comprise 3,478 from the main inventory and 132 from 360 additional records for 2002–2006. Across the 377 province–instrument pairs with scores, mean stringency is 1.7523.

| Input | Unit of observation |
| --- | --- |
| [province_tool_metrics.csv](province_tool_metrics.csv) | All 420 province–instrument pairs, with region and carbon-intensity group |
| [annual_stringency.csv](annual_stringency.csv) | One mean per observed province, instrument and year |
| [plot_points.csv](plot_points.csv) | Provincial coordinates with stringency rounded to two decimals for plotting and correlations |
| [breaks_verified.csv](breaks_verified.csv) | The 24 downward breaks, with their original policy-match status |

## Tables and figure

The [frequency table](Supplementary_Table_policy_frequency.csv) and [stringency table](Supplementary_Table_policy_stringency.csv) use unrounded values. The [group summaries](summary_by_tool_and_group.csv) report the number of observations for each instrument nationally, by region and by carbon-intensity group. [Alternative averages](baseline_options.csv) show how the results vary with weighting.

[Supplementary Fig. 1](Supplementary_Figure_policy_frequency_stringency_9tools.pdf) shows one point per province with an observed score. Panels a–i show FFR, ETS, RE, ECF, TR, CP, GGC, BFS and TAX, respectively. Panels c and f cover 25 and 21 provinces. Only Henan has an observed score in panel g, so no line or correlation is shown. The fitted lines and normal-approximation bands describe the plotted data.

BFS denotes broad financial support and IFS denotes industry-specific financial support. For emissions trading (ETS), the [matching criteria](../sensitivity/03_matching/DESIGN.md) distinguish policy references to trading from the operation of a local scheme.
