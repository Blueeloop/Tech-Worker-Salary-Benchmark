from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SURVEY = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2025"

FILES = {
    "survey_results_public_2025.csv": f"{SURVEY}/results.csv",
    "survey_schema_2025.csv": f"{SURVEY}/schema.csv",
    "wb_ppp_consumption_nga.json": "https://api.worldbank.org/v2/country/NGA/indicator/PA.NUS.PRVT.PP?format=json&per_page=100&date=2015:2025",
    "wb_ppp_gdp_nga.json": "https://api.worldbank.org/v2/country/NGA/indicator/PA.NUS.PPP?format=json&per_page=100&date=2015:2025",
    "wb_exchange_nga.json": "https://api.worldbank.org/v2/country/NGA/indicator/PA.NUS.FCRF?format=json&per_page=100&date=2015:2025",
}


def download(name: str, url: str) -> None:
    destination = RAW / name
    if destination.exists() and destination.stat().st_size > 1000:
        print(f"Exists: {name} ({destination.stat().st_size / 1_000_000:.1f} MB)")
        return
    RAW.mkdir(parents=True, exist_ok=True)
    with requests.get(
        url,
        timeout=180,
        stream=True,
        headers={"User-Agent": "30-days-of-data/1.0"},
    ) as response:
        response.raise_for_status()
        with destination.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    handle.write(chunk)
    print(f"Downloaded: {name} ({destination.stat().st_size / 1_000_000:.1f} MB)")


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        download(name, url)


if __name__ == "__main__":
    main()
