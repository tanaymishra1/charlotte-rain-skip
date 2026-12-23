import pandas as pd
import pytest

from prepare_data import prepare


def make_station(folder, change=None):
    dates = pd.date_range("2015-12-30", "2026-01-02")
    raw = pd.DataFrame({"STATION": "TEST", "DATE": dates, "LATITUDE": 33.4278,
                        "PRCP": 254, "TMAX": 300, "TMIN": 100})
    if change:
        raw = change(raw)
    raw.to_csv(folder / "TEST.csv", index=False)


def test_converts_units(tmp_path):
    make_station(tmp_path)
    out_file, days, latitude, gaps = prepare("TEST", "San Jose", tmp_path)
    data = pd.read_csv(out_file)
    assert out_file.name == "san-jose_daily_2016_2025.csv"
    assert days == len(data) == 3653
    assert data["date"].iloc[[0, -1]].tolist() == ["2016-01-01", "2025-12-31"]
    assert data.loc[0, ["rain_in", "tmax_f", "tmin_f"]].tolist() == [1.0, 86.0, 50.0]
    # not measured
    assert data["humidity_pct"].isna().all()
    assert latitude == 33.43
    assert gaps == {"PRCP": 0, "TMAX": 0, "TMIN": 0}


def test_fills_gaps(tmp_path):
    def change(raw):
        raw.loc[raw["DATE"] == "2020-05-02", ["PRCP", "TMAX"]] = None
        raw.loc[raw["DATE"] == "2020-05-03", "TMAX"] = 200
        # missing row
        return raw[raw["DATE"] != "2021-07-04"]

    make_station(tmp_path, change)
    out_file, days, _, gaps = prepare("TEST", "test", tmp_path)
    data = pd.read_csv(out_file, index_col="date")
    assert days == 3653
    assert gaps == {"PRCP": 2, "TMAX": 2, "TMIN": 1}
    assert data.loc["2020-05-02", "rain_in"] == 0
    # 30 C and 20 C
    assert data.loc["2020-05-02", "tmax_f"] == 77
    assert data.loc["2021-07-04", "rain_in"] == 0


def test_rejects_bad_stations(tmp_path):
    with pytest.raises(FileNotFoundError, match="Download it from"):
        prepare("TEST", "test", tmp_path)
    make_station(tmp_path, lambda raw: raw.drop(columns="TMAX"))
    with pytest.raises(ValueError, match="no TMAX"):
        prepare("TEST", "test", tmp_path)
    make_station(tmp_path, lambda raw: raw[raw["DATE"] < "2025-01-01"])
    with pytest.raises(ValueError, match="PRCP is missing on 10.0%"):
        prepare("TEST", "test", tmp_path)
    # nothing saved
    assert [f.name for f in tmp_path.iterdir()] == ["TEST.csv"]


def test_city_list(tmp_path):
    make_station(tmp_path)
    for city in ["durham", "charlotte", "durham"]:
        prepare("TEST", city, tmp_path)
    cities = pd.read_csv(tmp_path / "cities.csv")
    assert cities["city"].tolist() == ["charlotte", "durham"]
    assert cities["latitude"].tolist() == [33.43, 33.43]
