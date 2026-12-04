import pygridmet

# airport station
LAT = 35.22254
LON = -80.95433

OUT = "data/gridmet_et0_2016_2025.csv"


def main():
    # grass reference ET
    data = pygridmet.get_bycoords((LON, LAT), ("2016-01-01", "2025-12-31"), variables=["pet"])
    data = data.rename(columns={data.columns[0]: "et0_mm"})
    data.index = data.index.date
    data.index.name = "date"
    data.to_csv(OUT)
    print(f"Saved {len(data)} days to {OUT}")
    print(data.head())
    print("Average by month (mm/day):")
    print(data.groupby([d.month for d in data.index])["et0_mm"].mean().round(2))


if __name__ == "__main__":
    main()
