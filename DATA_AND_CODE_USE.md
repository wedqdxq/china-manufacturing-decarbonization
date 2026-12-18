# Data sources and terms of use

## Provincial panel

The [regional panels](sensitivity/02_model/inputs/) cover 30 provinces over 2000–2022. Provincial emissions are derived from EDGAR v8.0. Provincial input–output tables provide benchmark manufacturing shares. Socioeconomic and energy data come from the National Bureau of Statistics of China and provincial statistical yearbooks. Edition and table numbers are unavailable for some yearbook series.

The study groups 11 provinces in the east, 6 in the centre and 13 in the west. The western group includes Jilin and Heilongjiang. The [province list](sensitivity/02_model/inputs/province_levels.csv) records the grouping used in estimation.

## Policy records

The corpus combines 2,520 provincial documents from Dong et al., *China’s low-carbon policy intensity dataset from national- to prefecture-level over 2007–2022*, with 121 documents identified through targeted searches of PKULaw in seven provinces for 2002–2006. Coverage of this earlier period is geographically limited.

[Policy frequency](supplementary/) counts dated occurrences of each instrument in the 2007–2022 inventory. Stringency describes the requirements written into policy documents. Its calculation includes the earlier records where available. These scores do not measure enforcement.

The `Source manifest` sheet of the [workbook](data/Policy_frequency_stringency_and_breaks.xlsx) records the role and SHA-256 digest of each source file. Each identifier consists of `s-` followed by the first 12 hexadecimal characters of the digest.

## Terms of use

The original providers’ terms govern access to and reuse of third-party materials. The repository contains processed tables and excludes the original policy texts, emissions grids and third-party software. No software licence is specified for the analysis code.
