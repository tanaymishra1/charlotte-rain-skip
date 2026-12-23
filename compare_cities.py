import matplotlib.pyplot as plt
import pandas as pd

from rain_skip import DATA_DIR, load_city, recent_rain, seasons, timer_days
from sensitivity import TESTS, run
from water_balance import add_water_loss, compare


def summarize(data):
    timer = timer_days(data)
    savings = [run(data, crop_factor=value)["saved"] for value in TESTS["crop_factor"]]
    data = add_water_loss(data.copy())
    in_season = seasons(data)
    results = compare(data)
    return {
        "rain": sum(season["rain_in"].sum() for season in in_season) / len(in_season),
        "loss": sum(season["water_loss_in"].sum() for season in in_season) / len(in_season),
        "after_rain": timer.apply(recent_rain, axis=1).mean() * 100,
        "saved": (1 - results["Soil rule"][1] / results["Timer"][1]) * 100,
        "low": min(savings),
        "high": max(savings),
        "timer_dry_days": results["Timer"][4],
    }


def draw(table):
    table = table.sort_values("saved")
    plt.figure(figsize=(8, 4))
    # crop factor range
    errors = [table["saved"] - table["low"], table["high"] - table["saved"]]
    plt.barh(table.index, table["saved"], xerr=errors, color="#4a9b5f", ecolor="#333333", capsize=4)
    plt.title("Water saved by the soil rule vs a 3-day timer, Apr-Oct")
    plt.xlabel("Water saved (%). Lines show crop factors from 0.6 to 1.0")
    plt.xlim(0, 100)
    plt.tight_layout()
    plt.savefig("figures/cities.png", dpi=150)


def main():
    cities = pd.read_csv(DATA_DIR / "cities.csv")["city"]
    table = pd.DataFrame({city.replace("-", " ").title(): summarize(load_city(city)) for city in cities}).T

    print("Each city, April to October, 2016-2025\n")
    print("City         rain   water loss   timer after rain   soil rule saves   crop factor range   timer dry days")
    for city, row in table.sort_values("saved", ascending=False).iterrows():
        spread = f"{row['low']:.1f} to {row['high']:.1f}%"
        print(f"{city:<10}  {row['rain']:>5.1f}   {row['loss']:>10.1f}   {row['after_rain']:>15.1f}%   "
              f"{row['saved']:>14.1f}%   {spread:>17}   {int(row['timer_dry_days']):>14}")
    print("\nRain and water loss are inches per season. Dry days are totals for all 10 seasons.")
    draw(table)
    print("Saved chart to figures/cities.png")


if __name__ == "__main__":
    main()
