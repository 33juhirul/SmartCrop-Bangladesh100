from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    BASE_DIR
    / "data/processed/bangladesh/weather_data/weather_seasonal_by_district.csv"
)

OUTPUT_DIR = BASE_DIR / "data/processed/bangladesh/weather_data"

OUTPUT_FILE = OUTPUT_DIR / "weather_district_climatology.csv"


def main():

    print("Loading Bangladesh seasonal weather data...")

    df = pd.read_csv(INPUT_FILE)

    print("Historical records:", len(df))

    # Long-term seasonal averages for each district
    climatology = (
        df.groupby(
            ["district", "latitude", "longitude", "season"],
            as_index=False
        )
        .agg(
            temperature_avg_c=("temperature_avg_c", "mean"),
            temperature_max_c=("temperature_max_c", "mean"),
            temperature_min_c=("temperature_min_c", "mean"),
            rainfall_mm_total=("rainfall_mm_total", "mean"),
            humidity_percent=("humidity_percent", "mean"),
            solar_radiation_mj_m2_day=("solar_radiation_mj_m2_day", "mean"),
            wind_speed_m_s=("wind_speed_m_s", "mean"),
            years_available=("season_year", "nunique")
        )
    )

    # Sort output
    season_order = {
        "Rabi": 1,
        "Kharif-I": 2,
        "Kharif-II": 3
    }

    climatology["season_order"] = climatology["season"].map(season_order)

    climatology = (
        climatology
        .sort_values(["district", "season_order"])
        .drop(columns=["season_order"])
        .reset_index(drop=True)
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    climatology.to_csv(OUTPUT_FILE, index=False)

    print("\n========== CLIMATOLOGY SUMMARY ==========")

    print("Districts:", climatology["district"].nunique())
    print("Total records:", len(climatology))
    print("Seasons:", climatology["season"].unique().tolist())
    print("Missing values:", climatology.isnull().sum().sum())

    print("\n========== SAMPLE DATA ==========")
    print(climatology.head(10).round(2).to_string(index=False))

    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()