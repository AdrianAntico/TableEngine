"""Rebuild the gallery snapshots from the public files.

The programs under docs-site/examples read data/. They do not download.
Run this script to replace data/. Raw downloads are not committed.
"""
from __future__ import annotations

import csv
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RAW = ROOT / "_raw"
RETRIEVED = "13 December 2026"


def fetch(url, name):
    RAW.mkdir(parents=True, exist_ok=True)
    target = RAW / name
    if not target.is_file() or target.stat().st_size == 0:
        urllib.request.urlretrieve(url, target)
    return target.read_bytes()


def write_csv(name, rows, fields):
    path = DATA / name
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def co2_annual():
    text = fetch(
        "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_gl.txt",
        "co2_annmean_gl.txt",
    ).decode("utf-8")
    rows = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[0].isdigit():
            rows.append({"year": parts[0], "mean": parts[1], "unc": parts[2]})
    return write_csv("co2_annual.csv", rows, ["year", "mean", "unc"]), rows[-1]


def co2_monthly():
    text = fetch(
        "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv",
        "co2_mm_mlo.csv",
    ).decode("utf-8")
    rows = []
    for line in text.splitlines():
        if not line[:4].isdigit():
            continue
        year, month, _decimal, average, trend, *_rest = line.split(",")
        if average.startswith("-"):
            continue
        rows.append({"year": year, "month": str(int(month)), "average": average, "trend": trend})
    kept = rows[-24:]
    return write_csv("co2_monthly.csv", kept, ["year", "month", "average", "trend"]), kept[0], kept[-1]


def gistemp():
    text = fetch(
        "https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv",
        "gistemp.csv",
    ).decode("utf-8")
    rows = []
    for line in text.splitlines():
        if not line[:4].isdigit():
            continue
        parts = line.split(",")
        annual = parts[13]
        if annual == "***":
            continue
        rows.append({"year": parts[0], "anomaly": annual})
    return write_csv("gistemp_annual.csv", rows, ["year", "anomaly"]), rows[-1]


def fred(series):
    text = fetch(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}", f"{series}.csv").decode("utf-8")
    rows = []
    for line in text.splitlines()[1:]:
        date, value = line.split(",")
        if value in {".", ""}:
            continue
        rows.append((date, value))
    return rows


def treasury():
    ten = dict(fred("DGS10"))
    rows = []
    for date, two in fred("DGS2"):
        if date not in ten:
            continue
        spread = f"{float(ten[date]) - float(two):.2f}"
        rows.append({"date": date, "dgs2": two, "dgs10": ten[date], "spread": spread})
    kept = rows[-21:]
    return write_csv("treasury.csv", kept, ["date", "dgs2", "dgs10", "spread"]), kept[-1]


def series(filename, column):
    rows = [{"date": date, column: value} for date, value in fred({"unemployment": "UNRATE", "cpi": "CPIAUCSL"}[filename])]
    kept = rows[-24:]
    return write_csv(f"{filename}.csv", kept, ["date", column]), kept[-1]


def quakes():
    text = fetch(
        "https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2026-06-01&endtime=2026-12-01&minmagnitude=6&orderby=time",
        "quakes.csv",
    ).decode("utf-8")
    reader = csv.DictReader(text.splitlines())
    rows = []
    for item in reader:
        if item["type"] != "earthquake":
            continue
        rows.append({
            "time": item["time"],
            "place": item["place"],
            "magnitude": item["mag"],
            "depth_km": item["depth"],
        })
    return write_csv("earthquakes.csv", rows, ["time", "place", "magnitude", "depth_km"]), len(rows)


def world_bank():
    countries = json.loads(fetch(
        "https://api.worldbank.org/v2/country?format=json&per_page=400",
        "wb_country.json",
    ))[1]
    meta = {}
    for item in countries:
        region = item.get("region") or {}
        if region.get("id") in {None, "NA"}:
            continue
        meta[item["iso2Code"]] = {"name": item["name"], "region": region["value"].strip()}
    pop = json.loads(fetch(
        "https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?format=json&date=2024&per_page=400",
        "wb_pop.json",
    ))[1]
    gdp = json.loads(fetch(
        "https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.CD?format=json&date=2024&per_page=400",
        "wb_gdp.json",
    ))[1]
    population = []
    for region in sorted({item["region"] for item in meta.values()}):
        population.append({"region": region, "name": region, "depth": "0", "population": ""})
        members = sorted(
            (meta[item["country"]["id"]]["name"], item["value"])
            for item in pop
            if item["country"]["id"] in meta and meta[item["country"]["id"]]["region"] == region and item["value"] is not None
        )
        for name, value in members:
            population.append({"region": region, "name": name, "depth": "1", "population": str(int(value))})
    product = []
    for item in gdp:
        if item["country"]["id"] not in meta or item["value"] is None:
            continue
        product.append({"country": meta[item["country"]["id"]]["name"], "gdp": str(item["value"])})
    product.sort(key=lambda row: float(row["gdp"]), reverse=True)
    top = product[:12]
    n_pop = write_csv("population.csv", population, ["region", "name", "depth", "population"])
    n_gdp = write_csv("gdp.csv", top, ["country", "gdp"])
    return n_pop, n_gdp, next(row for row in population if row["name"] == "United States"), next(row for row in top if row["country"] == "United States")


def sources(facts):
    annual, monthly, temperature, yields, unemployment, prices, quake_count, pop_count, gdp_count, usa_pop, usa_gdp = facts
    text = f"""# Sources

Retrieved {RETRIEVED}. The note programs read the files in `data/`. They do not download anything. This script built those files from the public sources below. Raw downloads are not committed.

Nothing in a snapshot was edited to change a published figure. Where this script calculated a column, the paragraph says so.

## Annual carbon dioxide

- Source: NOAA Global Monitoring Laboratory, globally averaged marine surface annual mean CO2. Public domain.
- URL: `https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_gl.txt`
- Snapshot: `data/co2_annual.csv`. {annual[0]} years, {annual[1]} through {annual[2]['year']}.
- The last row is {annual[2]['year']}: mean {annual[2]['mean']} ppm, supplied uncertainty {annual[2]['unc']} ppm. That uncertainty is NOAA's published figure. It is not a confidence interval.

## Mauna Loa monthly carbon dioxide

- Source: NOAA Global Monitoring Laboratory, Mauna Loa monthly mean CO2. Public domain.
- URL: `https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv`
- Snapshot: `data/co2_monthly.csv`. The last 24 months that publish an average, {monthly[0]['year']}-{int(monthly[0]['month']):02d} through {monthly[1]['year']}-{int(monthly[1]['month']):02d}.
- Months with a negative missing average were left out. The deseasonalized column is NOAA's `deseasonalized` field.

## Temperature anomaly

- Source: NASA GISTEMP v4, Global-mean monthly Land-Ocean Temperature Index (GLB.Ts+dSST). Public domain.
- URL: `https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv`
- Snapshot: `data/gistemp_annual.csv`. Column `anomaly` is the published `J-D` annual mean, degrees Celsius. A year whose `J-D` cell is `***` is omitted.
- The last kept year is {temperature['year']}: {temperature['anomaly']}.

## Treasury yields

- Source: FRED, Federal Reserve Bank of St. Louis. Series DGS2 and DGS10, constant maturity, percent.
- URLs: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2` and `https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10`
- A missing print is `.` and is left out. A date is kept only when both series print.
- Snapshot: `data/treasury.csv`. The last 21 dates in that join. The latest is {yields['date']}: two-year {yields['dgs2']}, ten-year {yields['dgs10']}.
- `spread` is the ten-year print minus the two-year print, calculated in this script. It is not a published FRED series.

## Unemployment

- Source: FRED series UNRATE, percent, seasonally adjusted.
- URL: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=UNRATE`
- Snapshot: `data/unemployment.csv`. The last 24 prints. The latest is {unemployment['date']}: {unemployment['rate']}. The value is already in percent.

## Consumer prices

- Source: FRED series CPIAUCSL, consumer price index, all items, 1982-84=100, seasonally adjusted.
- URL: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL`
- Snapshot: `data/cpi.csv`. The last 24 prints. The latest is {prices['date']}: {prices['index']}.

## Earthquakes

- Source: U.S. Geological Survey Earthquake Catalog. Public domain.
- URL: `https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2026-06-01&endtime=2026-12-01&minmagnitude=6&orderby=time`
- Window: 1 June 2026 through 30 November 2026. The request end time is exclusive. Rows whose type is earthquake. {quake_count} events.
- Snapshot: `data/earthquakes.csv`. Magnitude and depth are the published columns. Place is the published `place` string.

## Population and GDP

- Source: World Bank API, indicators SP.POP.TOTL and NY.GDP.MKTP.CD, year 2024. CC BY 4.0.
- URLs: `https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?format=json&date=2024&per_page=400`, the same pattern for `NY.GDP.MKTP.CD`, and `https://api.worldbank.org/v2/country?format=json&per_page=400`.
- Aggregates whose region id is `NA` are excluded. A country is kept when that indicator is published.
- Population snapshot: `data/population.csv`. {pop_count} rows. A depth of 0 is the region name and the population cell is empty. A depth of 1 is one country. Region populations are not summed.
- The United States population row is {usa_pop['population']}.
- GDP snapshot: `data/gdp.csv`. The 12 largest published values, ordered in this script. {gdp_count} rows. The United States value is {usa_gdp['gdp']} current US dollars.
"""
    (ROOT / "SOURCES.md").write_text(text, encoding="utf-8", newline="\n")


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    n_annual, last_annual = co2_annual()
    first_annual_year = list(csv.DictReader((DATA / "co2_annual.csv").open(encoding="utf-8")))[0]["year"]
    n_month, first_month, last_month = co2_monthly()
    n_temp, last_temp = gistemp()
    n_yield, last_yield = treasury()
    n_unemp, last_unemp = series("unemployment", "rate")
    n_cpi, last_cpi = series("cpi", "index")
    n_quake = quakes()[0]
    n_pop, n_gdp, usa_pop, usa_gdp = world_bank()
    sources((
        (n_annual, first_annual_year, last_annual),
        (first_month, last_month),
        last_temp,
        last_yield,
        last_unemp,
        last_cpi,
        n_quake,
        n_pop,
        n_gdp,
        usa_pop,
        usa_gdp,
    ))
    print("wrote", DATA)


if __name__ == "__main__":
    main()
