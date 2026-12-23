# charlotte-rain-skip

How often does a sprinkler timer in Charlotte, NC water right after it already rained? And how much would a simple rain-aware schedule actually save? I used 10 years of NOAA weather data (2016 to 2025) to find out.

I made this to get experience with real weather data and to see how much water a smarter schedule could save.

I used an AI assistant to help write and review the code.

**Summary:** A fixed 3-day timer in Charlotte watered right after half an inch or more of rain 15.4% of the time (2016 to 2025). In simulation, watering only when the soil needs it used 46% less water than the timer with no dry days (27 to 65% less, depending on how much water the lawn loses). In three other cities, the same rule saved from 21% (San Jose) to 70% (Miami). These results are simulated from weather data, not measured in a real lawn.

## Results

A timer that waters every 3 days from April to October would water 720 times over the 10 seasons. 111 of those waterings (15.4%) came right after a day with at least half an inch of rain.

![Percent of timer waterings that came right after rain, by year](figures/after_rain_by_year.png)

I tested two rain-aware rules. Both water when it's been at least 3 days since the last watering, but skip a day if either of the 2 days before had at least half an inch of rain.

- Past rain only: 649 waterings, saving 71 (9.9%)
- Also knows today's rain, like a controller with a rain sensor: 598 waterings, saving 122 (16.9%)

![Waterings saved by each rule each year](figures/waterings_saved.png)

The past-rain rule saves only about 10%, even though about 15% of timer waterings came right after rain. My first explanation was that skipped waterings just got pushed back a day or two, but that was wrong. The real reason is that the rule can't see rain that hasn't fallen yet. 51 of its 649 waterings land on days that get half an inch or more of rain. Once the rule also knows today's rain, it saves 16.9%, which is more than the 15.4%. So a smart watering rule needs to know about today's rain, not just yesterday's.

## Watering by what the soil needs

The rain rules only skip waterings. The rest of the time they still water every 3 days, whether the lawn needs it or not. So I tried a rule that waters by need instead.

water_balance.py treats the soil like a bucket. Each day the lawn loses some water, which I estimate from that day's high and low temperature and how much sun Charlotte gets that time of year (the Hargreaves method from the FAO irrigation guide). Rain refills the bucket, and anything past full runs off. The soil rule waters 0.5 inch whenever the soil is at least 0.5 inch short.

To compare them fairly, I ran all four schedules through the same bucket, with every watering being 0.5 inch:

- Timer: 720 waterings, 36.0 in per season, 14.5 of it ran off, plus 18.4 in of rain
- Past rain only: 649 waterings, 32.5 in per season, 11.4 ran off, plus 18.1 in of rain
- Knows today's rain: 598 waterings, 29.9 in per season, 8.9 ran off, plus 18.1 in of rain
- Soil rule: 388 waterings, 19.4 in per season, none ran off, plus 16.5 in of rain

![Water used and water that ran off for each schedule](figures/water_used.png)

The simulation findings showed that the soil rule used 46% less water than the timer. The findings also showed that under all four schedules the soil never got more than an inch short. Since the rule only waters when the soil has room for the whole 0.5 inch, the zero watering runoff that shows up isn't really a finding. Rain runoff is different. When rain falls on soil that's already full, the extra is lost, and the timer keeps the soil full more often, so about 2 more inches of rain per season were lost under the timer than under the soil rule. The model can't tell water running off the top from water draining below the roots, so "runoff" here just means water the soil couldn't hold. The key finding from the simulation is that the soil rule needed approx. half as many waterings without the lawn drying out. The results come from simulated savings, not water measured in a real lawn. Next, I want to check these findings with a real soil moisture sensor (see Next steps).

The numbers also show how close rain alone comes. Over a season the lawn loses about 31 inches and rain brings about 28. The catch is that rain comes in big storms the soil can't hold, so some watering is still needed in between.

## Sensitivity of 46%

The soil rule depended on a few numbers that I picked, so I ran the timer and the soil rule while modifying one setting, while keeping the rest the same, to check the sensitivity of the finding of 46%.

| Setting changed | Range tested | Water saved vs timer |
|---|---|---|
| Crop factor (how thirsty the lawn is) | 0.6 to 1.0 | 65% to 27% |
| Refill point | 0.3 to 0.7 in short | 18% to 54% |
| Watering depth | 0.3 to 0.7 in | 16% to 51% |
| Rain | 20% less to 20% more | 43% to 47% |
| Dry day limit | 0.5 to 1.5 in | 46% every time |

![Water saved vs timer for each setting, changing one at a time](figures/sensitivity.png)

The most important setting I found was the crop factor. Once it got to 0.9, the timer started leaving the lawn dry on some days too (9 days at 0.9 and 85 at 1.0). A lawn that dries out faster just needs more water, whatever the schedule is. The refill point and the watering depth also need to line up. When the rule waters before the soil can hold a full watering, some of it runs off. Changing the rain by 20% either way only moved the savings a few points, and the dry day limit didn't change them at all, since it only decides which days get counted as dry.

So the 46% mostly comes down to how much water the lawn actually loses each day, and that's the number I estimated instead of measured. A soil moisture sensor would measure it directly.

## Checking my water loss estimate

My water loss estimate uses the Hargreaves method, which only needs temperature. To see how close it is, I compared it with gridMET, which calculates the same thing with the fuller Penman-Monteith method using sunlight, humidity and wind (compare_et.py).

| Month | My estimate (mm/day) | gridMET (mm/day) | Difference |
|---|---|---|---|
| April | 4.15 | 4.62 | -10% |
| May | 4.87 | 5.12 | -5% |
| June | 5.61 | 5.79 | -3% |
| July | 5.81 | 6.08 | -5% |
| August | 4.98 | 5.00 | 0% |
| September | 4.06 | 4.25 | -5% |
| October | 2.92 | 3.18 | -8% |

Over the whole season my estimate was 5% lower than gridMET, and the two followed each other closely from day to day (correlation 0.88). It was furthest off in April and October. When I ran the soil rule with gridMET's numbers instead of mine, it used 40.8% less water than the timer instead of 46.1%, which is still inside the range from the sensitivity check. Both are still estimates, so this doesn't replace measuring a real lawn.

## Other cities

I ran the same timer and soil rule on San Jose and Durham, where I've lived, and Miami, because it's so rainy. Everything is April to October with the same settings, and all of the weather comes from airport stations (Raleigh-Durham for Durham).

| City | Rain per season | Lawn water loss per season | Timer waterings right after rain | Water saved by soil rule | Range for crop factor 0.6 to 1.0 |
|---|---|---|---|---|---|
| Miami | 57.4 in | 28.7 in | 30.1% | 70.0% | 55% to 84% |
| Durham | 31.7 in | 31.1 in | 18.3% | 48.6% | 31% to 66% |
| Charlotte | 28.1 in | 31.2 in | 15.4% | 46.1% | 27% to 65% |
| San Jose | 1.8 in | 29.7 in | 0.4% | 21.3% | 1% to 42% |

![Water saved by the soil rule in each city](figures/cities.png)

All four lawns lose about the same amount of water, 29 to 31 inches a season. What changes is the rain, and the rainier the city, the more the soil rule saved.

San Jose is different. It hardly rains there from April to October, so skipping waterings after rain does almost nothing (0.8% saved even when the rule knows today's rain). The soil rule still saved 21% because the timer waters the same amount all season. In April and October the lawn needs less than that, so some of the water is wasted. In July it can need more, and the timer left the San Jose lawn too dry on 45 days, all in the summers of 2020 and 2024. The soil rule had no dry days in any of the four cities.

San Jose's 21% is also the least certain. With a crop factor of 1.0 the soil rule saves almost nothing there, because the lawn needs nearly everything the timer gives it. Miami lawns may be watered all year, so April to October doesn't show the whole picture there.

## How it works

```mermaid
flowchart LR
    noaa[NOAA daily file] --> prep[prepare_data.py]
    prep --> csv[(City 2016-2025 CSV)]
    csv --> skip[rain_skip.py]
    skip --> wb[water_balance.py]
    wb --> sens[sensitivity.py]
    skip --> model[rain_model.py]
    skip --> charts[charts.py]
    wb --> charts
    sens --> charts
    sens --> cities[compare_cities.py]
    grid[gridMET ET] --> getgm[get_gridmet.py]
    getgm --> cmp[compare_et.py]
    wb --> cmp
```

Each arrow means the next file uses the one before it.

prepare_data.py reads NOAA's daily weather file for a station (Charlotte Douglas Airport unless you pick another), cuts it down to 2016 through 2025, and converts NOAA's metric units to inches, °F and mph. The data folder has its own README that lists the source and what each column means.

rain_skip.py simulates the timer and both rules. The timer waters every third day from April 1 to October 31. All three use the same check for "right after rain": either of the 2 days before had 0.5 inches or more. The rules wait at least 3 days between waterings and skip any day that passes that check. The second rule also skips days that get 0.5 inches or more themselves. The settings are at the top of the file if you want to try different numbers.

water_balance.py estimates how much water a lawn loses each day and runs every schedule through the soil bucket. The settings at the top can be changed: 0.8 for lawn grass, 0.5 inch per watering, and 1 inch short for a dry day.

sensitivity.py runs the timer and the soil rule again while changing one setting at a time, and prints the table in the sensitivity section.

get_gridmet.py downloads gridMET's daily water loss estimate for the airport into the data folder, and compare_et.py compares it with mine month by month and runs the soil rule with it.

charts.py makes the four Charlotte charts above. compare_cities.py makes the city table and chart, using every city in data/cities.csv.

test_rules.py checks the timer, both rules and the model's waiting logic on 10 made-up days where I worked out the answers by hand. There's also a check that rain at the end of March still counts for April 1. test_water_balance.py checks the sun formula against the worked example in the FAO guide and the soil bucket on made-up days. test_sensitivity.py runs the sensitivity code on the real data and checks that the default settings still give 46.1%. test_compare_et.py checks the gridMET file, the unit conversions, and the 46.1% and 40.8% results. test_prepare_data.py checks the unit conversions and missing days on made-up station files, and test_cities.py checks that each city uses its own latitude and that the savings for all four cities stay the same. GitHub runs these tests on every push.

rain_model.py trains the rain model described below, cross-validates it, tests it and draws its ROC curve.

## Running it

```
pip install -r requirements.txt
python rain_skip.py
python water_balance.py
python sensitivity.py
python compare_et.py
python charts.py
python compare_cities.py
python rain_model.py
pytest
```

## Run it for your city

The timer, rain rules and soil rule work for other places too, as long as NOAA has a station there with daily rain and temperatures from 2016 to 2025. Here's how I did it with San Jose. Its data is already in the repo, so you can skip to step 4 to try it:

1. Find your station's ID in NOAA's [station list](https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt). It's a big page, so search it for your city's name. Airports are a good place to start, since the ones I tried had almost no missing days. San Jose's is USW00023293.
2. Download the station's file into the data folder. The link is the same for every station except for the ID at the end: https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/USW00023293.csv
3. Turn it into a city file:

```
python prepare_data.py USW00023293 "San Jose"
```

4. Run the scripts with your city:

```
python rain_skip.py --city "San Jose"
python water_balance.py --city "San Jose"
python sensitivity.py --city "San Jose"
```

Your city also gets added to the table and chart the next time you run compare_cities.py.

prepare_data.py saves the station's latitude, so the water loss estimate uses the right amount of sun. It also prints how many missing days it filled in, and stops if more than 5% are missing.

Some things to know before trusting the numbers:

- The season is April to October, which doesn't fit places that water all year, like Miami. You can change SEASON_START and SEASON_END at the top of rain_skip.py, for example to 1 and 12. The tests expect Charlotte's season, so some will fail after that.
- The 0.8 crop factor is for a typical lawn, and in Charlotte it changed the savings more than any other setting I tested. A different grass may need a different number.
- I only compared the water loss estimate with gridMET for Charlotte, so I don't know how close it is in other places.
- charts.py, compare_et.py and the rain model only use Charlotte.

## Can a model look ahead?

I also trained a model to guess whether tomorrow will get at least half an inch of rain, using today's weather: rain, temperature, humidity, pressure, wind, dew point and the month. It's a gradient-boosted decision tree model from scikit-learn. I checked it two ways: 5-fold cross-validation on 2016 to 2022, with folds in time order so the model never trains on the future, and a final test on 2023 to 2025.

It didn't work well. Its AUC was 0.63 in cross-validation and 0.61 on the test years, where 0.5 is random guessing and 1.0 is perfect. That's a little better than chance, but not by much.

![ROC curve for the rain model](figures/rain_model_roc.png)

Accuracy makes it look better than it is. Big rain followed only 7.9% of days, so guessing "no big rain" every day is right 92.1% of the time. A random 50/50 guess is right 50% of the time, and a random guess at the real rate is right 85.4%. The model was right 92.1% of the time at a 50% cutoff, which only ties with always guessing no.

Using it to delay watering didn't help much either. I added it to the rule that knows today's rain: on a day the rule would water, if the model's chance of big rain tomorrow is high enough, it waits one day. If the rain comes, that watering is skipped. On its own, that rule waters 180 times in 2023 to 2025.

- 30% cutoff: it waited once, rain didn't come, and nothing was saved
- 20% cutoff: it waited 9 times and rain came 3 times. It watered 4 fewer times, but the garden also went 6 extra days without water
- 10% cutoff: it waited 56 times and rain came only 7 times. It watered 18 fewer times, but most of that came from the garden going 49 extra days without water

Only the waits where rain really came count as savings. At best that's 7 waterings over three seasons, and it cost 49 dry days to get there.

I also tried more features, smaller trees, balancing the classes and a logistic regression. None of them got past an AUC of about 0.63 in cross-validation. So my models couldn't predict tomorrow's rain well from one station's daily numbers. For a real watering system, a weather forecast will probably work better than a model trained only on this data.

## Limits

The weather data comes from one station at the airport, so it won't match every yard in Charlotte. The rain rules only look at rain and assume half an inch is enough to skip a watering. The soil rule uses an estimate of water loss, not real measurements. It assumes lawn grass, a simple bucket that fills and empties evenly, and 0.5 inch per watering, and it ignores soil type, shade and slope. The data only has daily totals, so the rules that use today's weather assume the controller waters late in the day, after the rain has fallen.

I also looked for a way to check the water loss estimate. NC State's ECONet research stations calculate a fuller version of it (Penman-Monteith) using sunlight, humidity and wind. I searched Mecklenburg and the five counties around it (Union, Cabarrus, Gaston, Lincoln and Iredell), and none of them has an ECONet station. The stations there are airport, COOP and fire weather stations, and none of those measure sunlight. So I compared it against gridMET instead, a 4 km weather grid that has a daily Penman-Monteith estimate for the area around the airport (see Checking my water loss estimate above). Even by checking the results against data from gridMET, the comparisons will still be of estimates and theory, not actual lawn data from an experiment, which would be possible after implementing hardware/sensors.

## What I learned

This was my first time building a simulation. I also learned how to use shift() and groupby() in pandas, and that a model has to beat a simple guess before it's worth using. The first version of my rule watered on stormy days because it decided to water before looking at that day's rain, so now I check the order of steps and test them on small examples with known answers. Adding the soil bucket also taught me to check a formula against a published worked example before trusting it.

## Next steps

- Checking the soil estimate against a real soil moisture sensor
- Testing a real weather forecast instead of my own rain model

## License

MIT
