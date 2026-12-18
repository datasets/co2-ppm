<a className="gh-badge" href="https://datahub.io/core/co2-ppm"><img src="https://badgen.net/badge/icon/View%20on%20datahub.io/orange?icon=https://datahub.io/datahub-cube-badge-icon.svg&label&scale=1.25" alt="badge" /></a>

Atmospheric CO₂ averaged 427 ppm at Mauna Loa in 2025, up from 316 ppm in 1959, and is rising about 2.5 ppm a year, three times the pace of the 1960s. Monthly and annual atmospheric carbon dioxide concentrations and annual growth rates from NOAA Global Monitoring Laboratory. The two series cover Mauna Loa and the global marine surface average. Concentrations are dry-air mole fractions, expressed as parts per million (ppm).

## What stands out

The Mauna Loa annual mean rose from about 316 ppm in 1959 to 427 ppm in 2025. Exact values are in `data/co2-annmean-mlo.csv`.

## Data

Six CSV files provide monthly means, annual means and annual growth rates for Mauna Loa and the global series. Monthly dates use `YYYY-MM`; annual dates use `YYYY`. Numeric text and precision are preserved from the source. The monthly Mauna Loa columns are Date, Decimal Date, Average, Trend, Number of Days, Standard Deviation and Uncertainty. The global monthly series includes separate uncertainty columns for Average and Trend.

Negative values in the Mauna Loa monthly ancillary columns are source flags, not physical measurements: `-1` for unavailable daily counts, and negative standard deviations or uncertainties (including `-9.99` and `-0.99`) for unavailable or interpolated observations. These flags are retained verbatim. NOAA says missing months have been interpolated; the early Scripps observations lack daily-count and uncertainty information. The obsolete Interpolated column is no longer supplied by NOAA and is not included.

NOAA notes that the most recent observations are subject to revision. The Mauna Loa series incorporates Scripps Institution of Oceanography observations from March 1958 through April 1974. Following the November 2022 eruption, observations from December 2022 through July 4, 2023 were made at Maunakea; measurements at Mauna Loa resumed in July 2023. See the retained NOAA headers in `archive/` for source notes and citations.

## Source and licence

Data provided by NOAA Global Monitoring Laboratory, Boulder, Colorado, USA. Sources: [Mauna Loa](https://gml.noaa.gov/ccgg/trends/) and [global trends](https://gml.noaa.gov/ccgg/trends/global.html). Each resource in `datapackage.json` links its exact NOAA text download. The downloaded text, including NOAA's citation and methodology notes, is retained in `archive/`.

NOAA's [terms](https://gml.noaa.gov/about/disclaimer.html) state that government-server information is public domain unless annotated otherwise. Acknowledge NOAA and the source contributors; do not imply NOAA endorsement or present this reformatted package as official government material. NOAA's source headers credit the early Mauna Loa observations to Scripps. The package preserves that attribution and the data's informational content.

## Preparation and upkeep

Updated monthly by `.github/workflows/update.yml`. Run with Python 3 (standard library only):

```sh
./scripts/process.sh
python3 -m unittest discover -s scripts
```

The script downloads all six text files over HTTPS and checks column counts, numeric syntax, calendar dates, ascending unique dates and nonempty tables before writing any output. The workflow validates CSV values against their schemas and runs the shared DataPressr data gate before committing. A download or validation failure stops the refresh. To rebuild the saved snapshot without network access:

```sh
./scripts/process.sh --source-dir archive
```
