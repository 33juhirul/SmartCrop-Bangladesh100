import time
from pathlib import Path

import pandas as pd
import requests


BASE_DIR = Path(__file__).resolve().parents[2]

DISTRICT_FILE = BASE_DIR / "data/raw/bangladesh/bangladesh_districts.csv"
OUTPUT_FILE = BASE_DIR / "data/raw/bangladesh/bangladesh_NASA_POWER_weather_2000_2025.csv"

START_DATE = "20000101"
END_DATE = "20251231"

PARAMETERS = (
    "T2M,"
    "T2M_MAX,"
    "T2M_MIN,"
    "PRECTOTCORR,"
    "RH2M,"
    "ALLSKY_SFC_SW_DWN,"
    "WS10M"
)

API_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"


def download_weather(district, latitude, longitude):

    params = {
        "parameters": PARAMETERS,
        "community": "AG",
        "longitude": longitude,
        "latitude": latitude,
        "start": START_DATE,
        "end": END_DATE,
        "format": "JSON"
    }

    response = requests.get(API_URL, params=params, timeout=180)
    response.raise_for_status()

    data = response.json()
    weather = data["properties"]["parameter"]

    df = pd.DataFrame(weather)
    df.index.name = "date"
    df = df.reset_index()

    df = df.rename(columns={
        "T2M": "temperature_avg_c",
        "T2M_MAX": "temperature_max_c",
        "T2M_MIN": "temperature_min_c",
        "PRECTOTCORR": "rainfall_mm",
        "RH2M": "humidity_percent",
        "ALLSKY_SFC_SW_DWN": "solar_radiation_mj_m2_day",
        "WS10M": "wind_speed_m_s"
    })

    df["date"] = pd.to_datetime(df["date"], format="%Y%m%d")
    df["district"] = district
    df["latitude"] = latitude
    df["longitude"] = longitude

    return df


def main():

    districts = pd.read_csv(DISTRICT_FILE)

    print("Bangladesh districts:", len(districts))
    print("Starting NASA POWER download...")
    print("Date range:", START_DATE, "to", END_DATE)

    all_data = []
    failed = []

    for _, row in districts.iterrows():

        district = row["district"]
        latitude = row["latitude"]
        longitude = row["longitude"]

        print(f"\nDownloading: {district}")

        try:
            df = download_weather(
                district,
                latitude,
                longitude
            )

            all_data.append(df)

            print("SUCCESS:", district, "| Records:", len(df))

        except Exception as error:

            failed.append({
                "district": district,
                "error": str(error)
            })

            print("FAILED:", district, "|", error)

        time.sleep(1)

    if not all_data:
        raise RuntimeError("No weather data downloaded.")

    weather_df = pd.concat(all_data, ignore_index=True)

    columns = [
        "date",
        "district",
        "latitude",
        "longitude",
        "temperature_avg_c",
        "temperature_max_c",
        "temperature_min_c",
        "rainfall_mm",
        "humidity_percent",
        "solar_radiation_mj_m2_day",
        "wind_speed_m_s"
    ]

    weather_df = weather_df[columns]

    weather_df = weather_df.sort_values(
        ["district", "date"]
    ).reset_index(drop=True)

    weather_df.to_csv(OUTPUT_FILE, index=False)

    print("\n========== DOWNLOAD SUMMARY ==========")
    print("Successful districts:", weather_df["district"].nunique())
    print("Failed districts:", len(failed))
    print("Total records:", len(weather_df))
    print("Date range:", weather_df["date"].min(), "to", weather_df["date"].max())
    print("Output:", OUTPUT_FILE)

    if failed:
        print("\nFailed district list:")
        for item in failed:
            print(item["district"], ":", item["error"])

        pd.DataFrame(failed).to_csv(
            BASE_DIR / "data/raw/bangladesh/weather_download_failures.csv",
            index=False
        )


if __name__ == "__main__":
    main()