import pytest

from rain_skip import load_data
from sensitivity import run


@pytest.fixture(scope="module")
def data():
    return load_data()


def test_defaults(data):
    # README numbers
    result = run(data)
    assert result["saved"] == pytest.approx(46.1, abs=0.05)
    assert result["waterings"] == 388
    assert result["runoff"] == pytest.approx(0)
    assert result["rain_runoff"] == pytest.approx(165.2, abs=0.05)


def test_refill_passed(data):
    # earlier refills
    result = run(data, refill_at=0.3)
    assert result["waterings"] > 388
    assert result["runoff"] > 0


def test_loss_and_rain_change(data):
    # thirstier lawn
    assert run(data, crop_factor=1.0)["waterings"] > 388
    # less rain
    assert run(data, rain_scale=0.8)["waterings"] > 388


def test_amount_and_dry_limit_passed(data):
    # smaller waterings
    assert run(data, amount=0.3)["waterings"] > 388
    # stricter limit
    assert run(data, dry_limit=0.5)["timer_dry_days"] > 0


def test_data_unchanged(data):
    before = data["rain_in"].sum()
    run(data, rain_scale=1.2)
    assert data["rain_in"].sum() == before
    assert "water_loss_in" not in data
