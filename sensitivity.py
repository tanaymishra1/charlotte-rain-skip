from rain_skip import city_from_command_line
from water_balance import CROP_FACTOR, DRY_LIMIT, REFILL_AT, WATER_AMOUNT, add_water_loss, compare

# one at a time
TESTS = {
    "crop_factor": [0.6, 0.7, 0.8, 0.9, 1.0],
    "refill_at": [0.3, 0.4, 0.5, 0.6, 0.7],
    "amount": [0.3, 0.4, 0.5, 0.6, 0.7],
    "dry_limit": [0.5, 0.75, 1.0, 1.5],
    "rain_scale": [0.8, 0.9, 1.0, 1.1, 1.2],
}

DEFAULTS = {
    "crop_factor": CROP_FACTOR,
    "refill_at": REFILL_AT,
    "amount": WATER_AMOUNT,
    "dry_limit": DRY_LIMIT,
    "rain_scale": 1.0,
}


def run(data, crop_factor=CROP_FACTOR, refill_at=REFILL_AT, amount=WATER_AMOUNT,
        dry_limit=DRY_LIMIT, rain_scale=1.0):
    data = data.copy()
    # wetter or drier
    data["rain_in"] *= rain_scale
    data["rain_recent"] *= rain_scale
    data = add_water_loss(data, crop_factor)
    results = compare(data, amount, refill_at, dry_limit)
    timer = results["Timer"]
    soil = results["Soil rule"]
    return {
        "saved": (1 - soil[1] / timer[1]) * 100,
        "waterings": soil[0],
        "runoff": soil[2],
        "rain_runoff": soil[3],
        "dry_days": soil[4],
        "timer_dry_days": timer[4],
    }


def main():
    data = city_from_command_line("Change one setting at a time and see how much the savings move.")
    print("Soil rule vs timer, changing one setting at a time (others at default)\n")
    print("Setting       value   water saved   soil waterings   watering runoff   rain runoff   soil dry days   timer dry days")
    for name, values in TESTS.items():
        for value in values:
            result = run(data, **{name: value})
            mark = " *" if value == DEFAULTS[name] else ""
            print(f"{name:<12}  {value:>5}   {result['saved']:>10.1f}%   {result['waterings']:>14}   "
                  f"{result['runoff']:>15.1f}   {result['rain_runoff']:>11.1f}   {result['dry_days']:>13}   "
                  f"{result['timer_dry_days']:>14}{mark}")
        print()
    print("* = default setting. 2016-2025, 10 seasons. Runoff in inches, all seasons, soil rule only.")


if __name__ == "__main__":
    main()
