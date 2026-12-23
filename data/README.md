# Data

`charlotte_daily_2016_2025.csv` is daily weather for Charlotte Douglas International Airport (NOAA station USW00013881) from January 1, 2016 to December 31, 2025. It comes from NOAA's Global Historical Climatology Network daily dataset (GHCN-Daily), which is public domain.

To rebuild it, download the full station file from https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/USW00013881.csv into this folder, then run `python prepare_data.py` from the main folder.

`durham_daily_2016_2025.csv` (Raleigh-Durham International Airport, USW00013722), `miami_daily_2016_2025.csv` (Miami International Airport, USW00012839) and `san-jose_daily_2016_2025.csv` (San Jose, CA, USW00023293) come from the same dataset. Durham and Miami had no missing rain or temperatures. San Jose was missing rain on 1 day, highs on 9 and lows on 11.

The same script works for other NOAA stations. Download that station's file into this folder, then give the script the station ID and a city name, like `python prepare_data.py USW00023293 "San Jose"`. If a few days are missing, rain is counted as 0 and temperatures are filled in from the days around them, and it prints how many days that was. If more than 5% of the days are missing, it stops, since the results wouldn't mean much. After that, `rain_skip.py`, `water_balance.py` and `sensitivity.py` can use the city, like `python water_balance.py --city "San Jose"`, and `compare_cities.py` adds it to the comparison. The Charlotte charts, the rain model and the gridMET check are still only for Charlotte.

`cities.csv` lists each city's station and latitude.

Columns:

- `date`
- `rain_in`: rain for the day, in inches
- `tmax_f`, `tmin_f`: high and low temperature, °F
- `wind_mph`: average wind speed
- `humidity_pct`: average relative humidity
- `pressure_hpa`: average sea level pressure
- `dewpoint_f`: average dew point, °F

Humidity, pressure and dew point are missing on about 1 in 10 days, so those cells are blank.

`gridmet_et0_2016_2025.csv` is daily grass reference evapotranspiration from gridMET for the 4 km grid cell around the airport. It has two columns, `date` and `et0_mm` (mm per day). gridMET calculates it with the Penman-Monteith method from gridded weather data, so it is also an estimate, not a measurement. To rebuild it, run `pip install pygridmet`, then `python get_gridmet.py` from the main folder. The download is missing December 31 in 2016, 2020 and 2024 (leap years). Those days are outside the watering season, so the comparison isn't affected.
