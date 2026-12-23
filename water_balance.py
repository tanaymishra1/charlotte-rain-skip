from calendar import month_abbr

import numpy as np

from rain_skip import SEASON_END, SEASON_START, city_from_command_line, rule_days, seasons, timer_days

# lawn grass
CROP_FACTOR = 0.8

# soil bucket, inches
WATER_AMOUNT = 0.5
REFILL_AT = 0.5
DRY_LIMIT = 1.0


def sun_energy(day, latitude):
    # FAO-56 method
    lat = np.radians(latitude)
    distance = 1 + 0.033 * np.cos(2 * np.pi * day / 365)
    tilt = 0.409 * np.sin(2 * np.pi * day / 365 - 1.39)
    sunset = np.arccos(-np.tan(lat) * np.tan(tilt))
    angle = sunset * np.sin(lat) * np.sin(tilt) + np.cos(lat) * np.cos(tilt) * np.sin(sunset)
    return 24 * 60 / np.pi * 0.0820 * distance * angle


def daily_et(tmax_f, tmin_f, energy):
    tmax = (tmax_f - 32) / 1.8
    tmin = (tmin_f - 32) / 1.8
    spread = np.sqrt(np.maximum(tmax - tmin, 0))
    # Hargreaves, in mm
    et_mm = 0.0023 * ((tmax + tmin) / 2 + 17.8) * spread * energy * 0.408
    return et_mm / 25.4


def add_water_loss(data, crop_factor=CROP_FACTOR):
    energy = sun_energy(data["date"].dt.dayofyear, data["latitude"])
    data["water_loss_in"] = daily_et(data["tmax_f"], data["tmin_f"], energy) * crop_factor
    return data


def soil_check(season, should_water, amount=WATER_AMOUNT, dry_limit=DRY_LIMIT):
    short = 0
    applied, runoff, rain_runoff, dry_days = 0, 0, 0, 0
    watered = []
    for _, row in season.iterrows():
        # rain refills
        short += row["water_loss_in"] - row["rain_in"]
        # extra rain
        rain_runoff += max(-short, 0)
        short = max(short, 0)
        if should_water(row, short):
            watered.append(row["date"])
            applied += amount
            # runs off
            runoff += max(amount - short, 0)
            short = max(short - amount, 0)
        if short > dry_limit:
            dry_days += 1
    return applied, runoff, rain_runoff, dry_days, watered


def on_schedule(dates):
    dates = set(dates)
    return lambda row, short: row["date"] in dates


def when_dry(row, short, refill_at=REFILL_AT):
    return short >= refill_at


def compare(data, amount=WATER_AMOUNT, refill_at=REFILL_AT, dry_limit=DRY_LIMIT):
    schedules = {
        "Timer": on_schedule(timer_days(data)["date"]),
        "Past rain only": on_schedule(rule_days(data)["date"]),
        "Knows today's rain": on_schedule(rule_days(data, sensor=True)["date"]),
        "Soil rule": lambda row, short: when_dry(row, short, refill_at),
    }
    results = {}
    for name, rule in schedules.items():
        waterings, applied, runoff, rain_runoff, dry_days = 0, 0, 0, 0, 0
        for season in seasons(data):
            a, r, rr, d, watered = soil_check(season, rule, amount, dry_limit)
            waterings += len(watered)
            applied += a
            runoff += r
            rain_runoff += rr
            dry_days += d
        results[name] = (waterings, applied, runoff, rain_runoff, dry_days)
    return results


def main():
    data = add_water_loss(city_from_command_line("Compare watering schedules with a soil water balance."))
    in_season = seasons(data)
    years = len(in_season)
    loss = sum(season["water_loss_in"].sum() for season in in_season) / years
    rain = sum(season["rain_in"].sum() for season in in_season) / years

    months = f"{month_abbr[SEASON_START]}-{month_abbr[SEASON_END]}"
    print(f"Lawn water loss, {months}: {loss:.1f} in per season (crop factor {CROP_FACTOR})")
    print(f"Rain, {months}: {rain:.1f} in per season")
    print(f"Each watering: {WATER_AMOUNT} in. Soil rule waters when {REFILL_AT} in short.")
    print(f"Dry day: soil more than {DRY_LIMIT} in short\n")

    results = compare(data)
    timer_applied = results["Timer"][1]
    print("Schedule             waterings   applied   watering runoff   rain runoff   dry days   vs timer")
    for name, (waterings, applied, runoff, rain_runoff, dry_days) in results.items():
        less = "" if name == "Timer" else f"{(1 - applied / timer_applied) * 100:.1f}% less"
        print(f"{name:<19}  {waterings:>9}   {applied:>7.1f}   {runoff:>15.1f}   {rain_runoff:>11.1f}   "
              f"{dry_days:>8}   {less}")
    print(f"\n2016-2025, {years} seasons. Water amounts in inches.")
    print("Runoff is water the soil can't hold, whether it runs off the top or drains below the roots.")


if __name__ == "__main__":
    main()
