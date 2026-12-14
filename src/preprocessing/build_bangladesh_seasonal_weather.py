from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR
    / "data/raw/bangladesh/bangladesh_NASA_POWER_weather_2000_2025.csv"
)

OUTPUT_DIR = BASE_DIR / "data/processed/bangladesh/weather_data"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "weather_seasonal_by_district.csv"

SEASON_MONTHS = {
    "Rabi": [11, 12, 1, 2],
    "Kharif-I": [3, 4, 5, 6],
    "Kharif-II": [7, 8, 9, 10],
}


def assign_season(date):
    month = date.month

    if month in [11, 12, 1, 2]:
        return "Rabi"

    elif month in [3, 4, 5, 6]:
        return "Kharif-I"

    return "Kharif-II"


def assign_season_year(row):
    date = row["date"]

    # Rabi season: November to February.
    # November and December belong to the following season year.
    if row["season"] == "Rabi":
        return date.year + 1 if date.month >= 11 else date.year

    return date.year


def main():

    print("Loading Bangladesh weather dataset...")

    df = pd.read_csv(INPUT_FILE, parse_dates=["date"])

    print("Original records:", len(df))

    # Assign season and season year
    df["season"] = df["date"].apply(assign_season)

    df["season_year"] = df.apply(
        assign_season_year,
        axis=1
    )

    # Aggregate daily weather into seasonal statistics
    seasonal = (
        df.groupby(
            ["district", "latitude", "longitude", "season_year", "season"],
            as_index=False
        )
        .agg(
            temperature_avg_c=("temperature_avg_c", "mean"),
            temperature_max_c=("temperature_max_c", "mean"),
            temperature_min_c=("temperature_min_c", "mean"),
            rainfall_mm_total=("rainfall_mm", "sum"),
            humidity_percent=("humidity_percent", "mean"),
            solar_radiation_mj_m2_day=("solar_radiation_mj_m2_day", "mean"),
            wind_speed_m_s=("wind_speed_m_s", "mean"),
            days_recorded=("date", "count"),
            start_date=("date", "min"),
            end_date=("date", "max")
        )
    )

    # Expected complete season duration
    seasonal["expected_days"] = seasonal["season"].map({
        "Rabi": 120,       # 30 + 31 + 31 + 28 (leap years vary)
        "Kharif-I": 122,   # March to June
        "Kharif-II": 123   # July to October
    })

    # Remove incomplete seasons
    seasonal = seasonal[
        seasonal["days_recorded"] >= seasonal["expected_days"]
    ].copy()

    # Remove helper column
    seasonal.drop(columns=["expected_days"], inplace=True)

    # Sort records
    seasonal = seasonal.sort_values(
        ["district", "season_year", "season"]
    ).reset_index(drop=True)

    # Save
    seasonal.to_csv(OUTPUT_FILE, index=False)

    print("\n========== SEASONAL WEATHER SUMMARY ==========")
    print("Districts:", seasonal["district"].nunique())
    print("Total seasonal records:", len(seasonal))
    print("Seasons:", seasonal["season"].unique().tolist())
    print("Year range:", seasonal["season_year"].min(), "to", seasonal["season_year"].max())
    print("Missing values:", seasonal.isnull().sum().sum())
    print("Output:", OUTPUT_FILE)

    print("\n========== RECORDS BY SEASON ==========")
    print(seasonal.groupby("season").size())

    print("\n========== SAMPLE DATA ==========")
    print(seasonal.head(10).to_string(index=False))


if __name__ == "__main__":
    main()