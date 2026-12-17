# Policy frequency, stringency and supplementary panels

Run `python regenerate_from_tables.py` in this directory, or use the script path
from the package root. Dependencies are in `requirements-figures.txt`. The script
reads four local CSV files and calls `build_supplementary_figures.py`; it does not
require the original project directory or policy full texts.

## Inputs and definitions

- `province_tool_metrics.csv`: 420 province–instrument combinations, including
  377 with observed stringency, and study-region and carbon-intensity group labels.
- `annual_stringency.csv`: 3,610 province–instrument–year means. The main
  2007–2022 inventory contributes 3,478 means and 9,183 dated instrument records;
  targeted 2002–2006 additions contribute 132 means and 360 records.
- `plot_points.csv`: plotted frequency and stringency coordinates. Stringency
  retains the archived two-decimal plotting precision; tables use unrounded means.
- `breaks_verified.csv`: all 24 downward breaks, with historical matched status.

Frequency counts dated document–instrument occurrences in the 2007–2022 main
inventory; one document can contribute several instrument occurrences. Six
document identifiers account for 16 scored records without a year and are not
included in this dated measure. Mean written stringency first averages records
within province–instrument–year and then averages years with observations.
Missing years are neither zero-filled nor carried forward.

Regional frequency averages include all provinces, with zero recorded frequency
where absent. Stringency averages include only observed province–instrument
pairs, with denominators reported separately. The study-specific western group
includes Jilin and Heilongjiang. This is not an official geographical division.

The cumulative frequency mean is 9,183/30 = 306.10 occurrences per province.
Mean stringency is 1.7522782957365 across 377 observed province–instrument pairs,
including available early supplementary records. This is not an estimate of
complete nationwide policy effort over 2000–2022. Other aggregation conventions
are listed separately in `baseline_options.csv` after regeneration.

## Outputs

The entry point generates national/regional frequency and stringency tables,
denominator-explicit summaries for seven groups, a nine-panel supplementary
figure, individual panels and `portable_reproduction_check.json`.

Panel order is a FFR, b ETS, c RE, d ECF, e TR, f CP, g GGC, h BFS and i TAX.
Points represent provinces with observed scores. Fits and normal-approximation
bands are descriptive; correlations use the plotted two-decimal values.
Panel c has 25 observed provinces, f has 21, and g only Henan; the latter has no
correlation or fitted line. Missing stringency is not displayed as zero.
IFS means industry-specific financial support; BFS means broad financial
support. ETS text records do not imply operation of a local trading pilot in
every province; matching eligibility is treated separately.

Checks cover the annual-to-province means, all 420 province–instrument
combinations, 9,183 dated occurrences and the 24-break input. The verified break
magnitudes range from 9.4800501550784% (Henan, 2015) to 33.4768620522113%
(Heilongjiang, 2005). The historical 22 matched breaks have the same extrema.
The capacity-control point with 27 occurrences and stringency 2.6525 is Liaoning;
its stringency is an average of 10 observed annual means, not a direct average
of its 27 records.

These routines reproduce descriptive tables and plots from prepared inputs.
They do not independently validate the upstream policy classification, scoring
or causal interpretation. The accompanying workbook is in `../data/`.
