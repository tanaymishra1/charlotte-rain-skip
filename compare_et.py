import pandas as pd

from rain_skip import load_data, seasons
from water_balance import CROP_FACTOR, add_water_loss, compare

GRIDMET = "data/gridmet_et0_2016_2025.csv"
MM_PER_INCH = 25.4


def load_gridmet(path=GRIDMET):
    return pd.read_csv(path, parse_dates=["date"])


def add_both(data, gridmet):
    data = add_water_loss(data.copy())
    # back to mm
    data["hargreaves_mm"] = data["water_loss_in"] / CROP_FACTOR * MM_PER_INCH
    return data.merge(gridmet, on="date", how="left")


def use_gridmet(data):
    data = data.copy()
    # gridMET instead
    data["water_loss_in"] = data["et0_mm"] / MM_PER_INCH * CROP_FACTOR
    return data


def saved(data):
    results = compare(data)
    timer = results["Timer"]
    soil = results["Soil rule"]
    return (1 - soil[1] / timer[1]) * 100, soil[0], timer[3]


def main():
    data = add_both(load_data(), load_gridmet())
    season = pd.concat(seasons(data))
    by_month = season.groupby(season["date"].dt.month)[["hargreaves_mm", "et0_mm"]].mean()

    print("Average water loss for grass, mm per day (April to October, 2016-2025)\n")
    print("Month   My estimate   gridMET   Difference")
    for month, row in by_month.iterrows():
        diff = (row["hargreaves_mm"] / row["et0_mm"] - 1) * 100
        print(f"{month:>5}   {row['hargreaves_mm']:>11.2f}   {row['et0_mm']:>7.2f}   {round(diff):>+9d}%")
    total = (season["hargreaves_mm"].sum() / season["et0_mm"].sum() - 1) * 100
    corr = season["hargreaves_mm"].corr(season["et0_mm"])
    side = "lower" if total < 0 else "higher"
    print(f"\nWhole season: my estimate is {abs(total):.0f}% {side} than gridMET. Day to day correlation: {corr:.2f}")

    mine = saved(data)
    theirs = saved(use_gridmet(data))
    print(f"\nSoil rule vs timer with my estimate: {mine[0]:.1f}% less water, {mine[1]} waterings")
    print(f"Soil rule vs timer with gridMET:     {theirs[0]:.1f}% less water, {theirs[1]} waterings "
          f"(timer dry days: {theirs[2]})")


if __name__ == "__main__":
    main()
