# Matching policy events to breaks

Run `python sensitivity/03_matching/run_matching_sensitivity.py` from the repository root. The script uses the Python standard library and writes tables to [results](results/). Use `--output-dir PATH` for a separate output directory.

The analysis compares [1,004 policy events](inputs/events.csv) with [24 downward breaks](inputs/breaks.csv). Each window gives the earliest and latest eligible policy year relative to the break. E0 excludes the 2017 broad financial support event in Inner Mongolia. E1 includes it at its recorded score. Its original eligibility remains uncertain.

| Window | Years relative to break | E0 links | E0 breaks | E1 links | E1 breaks |
| --- | --- | ---: | ---: | ---: | ---: |
| B1 | −1 to 0 | 82 | 22 | 83 | 23 |
| B2 | −2 to 0 | 118 | 22 | 119 | 23 |
| B3 | −3 to 0 | 182 | 24 | 183 | 24 |
| S2 | −2 to +2 | 195 | 24 | 197 | 24 |
| S3 | −3 to +3 | 300 | 24 | 302 | 24 |

A link is one event matched to one break. The E0 baseline (B2) contains 118 links and 108 distinct break–instrument pairs. The 119 links in E1 under B2 cover 23 breaks. The [original table](inputs/historical.csv) also contains 119 links but covers 22 breaks and includes a [different ETS record](jiangsu_ETS_scope.md).

## Results

| File | Contents |
| --- | --- |
| [scenario_summary.csv](results/scenario_summary.csv) | Counts, changes in portfolio composition and allocation errors for the ten scenarios |
| [candidate_decisions.csv](results/candidate_decisions.csv) | All candidate links and the reason for retaining or excluding each one |
| [episode_comparison.csv](results/episode_comparison.csv) | Instrument sets and their overlap with the baseline for each of the 24 breaks |
| [allocated_events.csv](results/allocated_events.csv) | Signed change allocated to each matched event |
| [tool_allocation_summary.csv](results/tool_allocation_summary.csv) | Average absolute allocations by instrument, event and province |
| [cooccurrence_pairs.csv](results/cooccurrence_pairs.csv) | Number of breaks associated with each pair of instruments |
| [run_manifest.json](results/run_manifest.json) | File checksums and numerical checks |

The [matching and allocation rules](DESIGN.md) explain the separate comparisons for the original denominator and eligibility for emissions trading.
