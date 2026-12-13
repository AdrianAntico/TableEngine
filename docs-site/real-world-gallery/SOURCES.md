# Sources

Retrieved 13 December 2026. The table programs read the files in `data/`. They do not download anything. This script built those files from the public sources below. Raw downloads are not committed.

Nothing in a snapshot was edited to change a published figure. Where this script calculated a column, the paragraph says so.

## Annual carbon dioxide

- Source: NOAA Global Monitoring Laboratory, globally averaged marine surface annual mean CO2. Public domain.
- URL: `https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_gl.txt`
- Snapshot: `data/co2_annual.csv`. 47 years, 1979 through 2025.
- The last row is 2025: mean 425.63 ppm, supplied uncertainty 0.05 ppm. That uncertainty is NOAA's published figure. It is not a confidence interval.

## Mauna Loa monthly carbon dioxide

- Source: NOAA Global Monitoring Laboratory, Mauna Loa monthly mean CO2. Public domain.
- URL: `https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv`
- Snapshot: `data/co2_monthly.csv`. The last 24 months that publish an average, 2024-11 through 2026-10.
- Months with a negative missing average were left out. The deseasonalized column is NOAA's `deseasonalized` field.

## Temperature anomaly

- Source: NASA GISTEMP v4, Global-mean monthly Land-Ocean Temperature Index (GLB.Ts+dSST). Public domain.
- URL: `https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv`
- Snapshot: `data/gistemp_annual.csv`. Column `anomaly` is the published `J-D` annual mean, degrees Celsius. A year whose `J-D` cell is `***` is omitted.
- The last kept year is 2025: 1.19.

## Treasury yields

- Source: FRED, Federal Reserve Bank of St. Louis. Series DGS2 and DGS10, Board of Governors H.15, constant maturity, percent.
- License: [FRED Services Terms of Use](https://fred.stlouisfed.org/legal), retrieved 13 December 2026. Cite the publishing agency and that the series was accessed via FRED. The copyright label is on each series page. These notes do not republish a FRED graph.
- URLs: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2` and `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10`
- A missing print is `.` and is left out. A date is kept only when both series print.
- Snapshot: `data/treasury.csv`. The last 21 dates in that join. The latest is 2026-12-10: two-year 4.78, ten-year 4.93.
- `spread` is the ten-year print minus the two-year print, calculated in this script. It is not a published FRED series.

## Unemployment

- Source: FRED series UNRATE, Bureau of Labor Statistics, percent, seasonally adjusted.
- License: [FRED Services Terms of Use](https://fred.stlouisfed.org/legal), retrieved 13 December 2026. Cite the publishing agency and that the series was accessed via FRED. The copyright label is on the series page. These notes do not republish a FRED graph.
- URL: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=UNRATE`
- Snapshot: `data/unemployment.csv`. The last 24 prints. The latest is 2026-11-01: 4.0. The value is already in percent.

## Consumer prices

- Source: FRED series CPIAUCSL, Bureau of Labor Statistics, consumer price index, all items, 1982-84=100, seasonally adjusted.
- License: [FRED Services Terms of Use](https://fred.stlouisfed.org/legal), retrieved 13 December 2026. Cite the publishing agency and that the series was accessed via FRED. The copyright label is on the series page. These notes do not republish a FRED graph.
- URL: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL`
- Snapshot: `data/cpi.csv`. The last 24 prints. The latest is 2026-11-01: 337.196.

## Earthquakes

- Source: U.S. Geological Survey Earthquake Catalog. Public domain.
- URL: `https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2026-06-01&endtime=2026-12-01&minmagnitude=6&orderby=time`
- Window: 1 June 2026 through 30 November 2026. The request end time is exclusive. Rows whose type is earthquake. 83 events.
- Snapshot: `data/earthquakes.csv`. Magnitude and depth are the published columns. Place is the published `place` string.

## Population and GDP

- Source: World Bank API, indicators SP.POP.TOTL and NY.GDP.MKTP.CD, year 2024. CC BY 4.0.
- URLs: `https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?format=json&date=2024&per_page=400`, the same pattern for `NY.GDP.MKTP.CD`, and `https://api.worldbank.org/v2/country?format=json&per_page=400`.
- Aggregates whose region id is `NA` are excluded. A country is kept when that indicator is published.
- Population snapshot: `data/population.csv`. 224 rows. A depth of 0 is the region name and the population cell is empty. A depth of 1 is one country. Region populations are not summed.
- The United States population row is 340003797.
- GDP snapshot: `data/gdp.csv`. The 12 largest published values, ordered in this script. 12 rows. The United States value is 29298013000000 current US dollars.
