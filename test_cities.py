import pandas as pd
import pytest

from rain_skip import load_city, recent_rain, timer_days
from sensitivity import run
from water_balance import add_water_loss, compare


def make_cities(folder):
    # same weather
    dates = pd.date_range("2024-04-01", "2024-10-31")
    data = pd.DataFrame({"date": dates, "rain_in": 0.0, "tmax_f": 90.0, "tmin_f": 60.0})
    for city in ["miami", "san-jose"]:
        data.to_csv(folder / f"{city}_daily_2016_2025.csv", index=False)
    pd.DataFrame({"city": ["miami", "san-jose"], "station": ["A", "B"],
                  "latitude": [25.79, 37.36]}).to_csv(folder / "cities.csv", index=False)


def test_uses_city_latitude(tmp_path):
    make_cities(tmp_path)
    miami = add_water_loss(load_city("miami", tmp_path)).set_index("date")["water_loss_in"]
    san_jose = add_water_loss(load_city("San Jose", tmp_path)).set_index("date")["water_loss_in"]
    # longer summer days
    assert san_jose["2024-06-21"] > miami["2024-06-21"]
    # lower fall sun
    assert san_jose["2024-10-15"] < miami["2024-10-15"]


def test_unknown_city(tmp_path):
    make_cities(tmp_path)
    with pytest.raises(ValueError, match="No data for Reno. Ready to use: miami, san-jose"):
        load_city("Reno", tmp_path)


def test_charlotte_results():
    data = load_city()
    timer = timer_days(data)
    assert (len(timer), timer.apply(recent_rain, axis=1).sum()) == (720, 111)
    results = compare(add_water_loss(data))
    assert results["Timer"][1] == pytest.approx(360)
    assert results["Soil rule"][1] == pytest.approx(194)


@pytest.mark.parametrize("city, saved", [("miami", 70.0), ("durham", 48.6), ("charlotte", 46.1), ("san-jose", 21.3)])
def test_city_savings(city, saved):
    assert run(load_city(city))["saved"] == pytest.approx(saved, abs=0.05)
