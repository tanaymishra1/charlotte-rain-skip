import pandas as pd
import pytest

from compare_et import CROP_FACTOR, add_both, load_gridmet, saved, use_gridmet
from rain_skip import load_data


@pytest.fixture(scope="module")
def data():
    return add_both(load_data(), load_gridmet())


def test_gridmet_file():
    gridmet = load_gridmet()
    assert len(gridmet) == 3650
    assert gridmet["et0_mm"].notna().all()
    assert gridmet["date"].is_unique


def test_units():
    # one inch
    day = pd.DataFrame({"date": [pd.Timestamp("2020-07-01")], "et0_mm": [25.4]})
    assert use_gridmet(day)["water_loss_in"].iloc[0] == pytest.approx(CROP_FACTOR)


def test_same_units(data):
    # mm both
    july = data[data["date"].dt.month == 7]
    assert july["hargreaves_mm"].mean() == pytest.approx(july["et0_mm"].mean(), rel=0.1)


def test_savings(data):
    assert saved(use_gridmet(data))[0] == pytest.approx(40.8, abs=0.05)
    # original untouched
    assert saved(data)[0] == pytest.approx(46.1, abs=0.05)
