import argparse
from pathlib import Path

import pandas as pd

DATA_DIR = Path("data")
START, END = "2016-01-01", "2025-12-31"
NEEDED = ["PRCP", "TMAX", "TMIN"]
MAX_MISSING = 5  # percent
NOAA_URL = "https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/"


def read_station(path):
    raw = pd.read_csv(path, low_memory=False, parse_dates=["DATE"])
    missing = [name for name in NEEDED if name not in raw]
    if missing:
        raise ValueError(f"This station has no {', '.join(missing)} data. Try another one.")
    latitude = round(float(raw["LATITUDE"].iloc[-1]), 2)
    # every day
    raw = raw.set_index("DATE").reindex(pd.date_range(START, END, name="DATE"))
    return raw, latitude


def fill_gaps(raw):
    raw = raw.copy()
    gaps = {name: int(raw[name].isna().sum()) for name in NEEDED}
    for name, count in gaps.items():
        percent = count / len(raw) * 100
        if percent > MAX_MISSING:
            raise ValueError(f"{name} is missing on {percent:.1f}% of days, "
                             f"over the {MAX_MISSING}% limit. Try another station.")
    # assume dry
    raw["PRCP"] = raw["PRCP"].fillna(0)
    # nearby days
    for name in ["TMAX", "TMIN"]:
        raw[name] = raw[name].interpolate(limit_direction="both")
    return raw, gaps


def convert(raw):
    # optional columns
    raw = raw.reindex(columns=NEEDED + ["AWND", "RHAV", "ASLP", "ADPT"])
    # unit conversions
    data = pd.DataFrame()
    data["date"] = raw.index.date
    raw = raw.reset_index(drop=True)
    data["rain_in"] = (raw["PRCP"] / 254).round(2)
    data["tmax_f"] = (raw["TMAX"] / 10 * 9 / 5 + 32).round(1)
    data["tmin_f"] = (raw["TMIN"] / 10 * 9 / 5 + 32).round(1)
    data["wind_mph"] = (raw["AWND"] / 10 * 2.23694).round(1)
    data["humidity_pct"] = raw["RHAV"]
    data["pressure_hpa"] = (raw["ASLP"] / 10).round(1)
    data["dewpoint_f"] = (raw["ADPT"] / 10 * 9 / 5 + 32).round(1)
    return data


def save_city(city, station, latitude, path):
    cities = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=["city", "station", "latitude"])
    rows = cities[cities["city"] != city].to_dict("records")
    rows.append({"city": city, "station": station, "latitude": latitude})
    pd.DataFrame(rows).sort_values("city").to_csv(path, index=False)


def prepare(station, city, folder=DATA_DIR):
    city = "-".join(city.lower().split())
    raw_file = folder / f"{station}.csv"
    if not raw_file.exists():
        raise FileNotFoundError(f"{raw_file} not found. Download it from {NOAA_URL}{station}.csv")
    raw, latitude = read_station(raw_file)
    raw, gaps = fill_gaps(raw)
    data = convert(raw)
    out_file = folder / f"{city}_daily_{START[:4]}_{END[:4]}.csv"
    data.to_csv(out_file, index=False)
    save_city(city, station, latitude, folder / "cities.csv")
    return out_file, len(data), latitude, gaps


def main():
    parser = argparse.ArgumentParser(description="Turn a NOAA station file into a city's daily weather file.")
    parser.add_argument("station", nargs="?", default="USW00013881", help="NOAA station ID, like USW00013881")
    parser.add_argument("city", nargs="?", help="name for the city, like charlotte")
    args = parser.parse_args()
    if args.city is None:
        if args.station != "USW00013881":
            parser.error("add a city name after the station ID")
        args.city = "charlotte"
    try:
        out_file, days, latitude, gaps = prepare(args.station, args.city)
    except (FileNotFoundError, ValueError) as error:
        raise SystemExit(str(error)) from None
    print(f"Saved {days} days to {out_file} (latitude {latitude})")
    print(f"Missing days filled in: rain {gaps['PRCP']} (counted as dry), "
          f"high {gaps['TMAX']}, low {gaps['TMIN']} (from nearby days)")


if __name__ == "__main__":
    main()
