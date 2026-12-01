from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

SURVEY = RAW / "survey_results_public_2025.csv"
MIN_SALARY = 100
MAX_SALARY = 1_000_000
BOOTSTRAPS = 1_000
MIN_GROUP_N = 100
MIN_COUNTRY_N = 50
RNG = np.random.default_rng(42)

REMOTE_MAP = {
    "Remote": "Remote",
    "In-person": "In-person",
    "Hybrid (some remote, leans heavy to in-person)": "Hybrid",
    "Hybrid (some in-person, leans heavy to flexibility)": "Hybrid",
    "Your choice (very flexible, you can come in when you want or just as needed)": "Hybrid",
}


def latest_world_bank(filename: str) -> tuple[int, float]:
    payload = json.loads((RAW / filename).read_text(encoding="utf-8"))
    rows = [row for row in payload[1] if row["value"] is not None]
    latest = max(rows, key=lambda row: row["date"])
    return int(latest["date"]), float(latest["value"])


def bootstrap_median(values: np.ndarray) -> tuple[float, float]:
    if len(values) < 2:
        return np.nan, np.nan
    draws = RNG.choice(values, size=(BOOTSTRAPS, len(values)), replace=True)
    medians = np.median(draws, axis=1)
    return float(np.percentile(medians, 2.5)), float(np.percentile(medians, 97.5))


def summarize(frame: pd.DataFrame, column: str, min_n: int) -> pd.DataFrame:
    rows = []
    for name, group in frame.dropna(subset=[column]).groupby(column):
        values = group["salary_usd"].to_numpy(dtype=float)
        if len(values) < min_n:
            continue
        low, high = bootstrap_median(values)
        rows.append(
            {
                "group": name,
                "n": len(values),
                "median_usd": float(np.median(values)),
                "ci_low_usd": low,
                "ci_high_usd": high,
            }
        )
    return pd.DataFrame(rows).sort_values("median_usd", ascending=False)


def experience_band(value: float) -> str | float:
    if pd.isna(value):
        return np.nan
    if value <= 2:
        return "0-2 years"
    if value <= 5:
        return "3-5 years"
    if value <= 10:
        return "6-10 years"
    if value <= 15:
        return "11-15 years"
    return "16+ years"


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    usecols = [
        "ResponseId",
        "Country",
        "Employment",
        "MainBranch",
        "RemoteWork",
        "DevType",
        "WorkExp",
        "ConvertedCompYearly",
        "LanguageHaveWorkedWith",
    ]
    raw = pd.read_csv(SURVEY, usecols=usecols)
    keep = (
        raw["ConvertedCompYearly"].between(MIN_SALARY, MAX_SALARY)
        & raw["Employment"].isin(
            ["Employed", "Independent contractor, freelancer, or self-employed"]
        )
        & raw["MainBranch"].eq("I am a developer by profession")
    )
    sample = raw.loc[keep].copy()
    sample["salary_usd"] = sample["ConvertedCompYearly"].astype(float)
    sample["remote_group"] = sample["RemoteWork"].map(REMOTE_MAP)
    sample["work_exp"] = pd.to_numeric(sample["WorkExp"], errors="coerce")
    sample["experience_band"] = sample["work_exp"].map(experience_band)

    ppp_year, ppp_consumption = latest_world_bank("wb_ppp_consumption_nga.json")
    gdp_ppp_year, ppp_gdp = latest_world_bank("wb_ppp_gdp_nga.json")
    exchange_year, exchange_rate = latest_world_bank("wb_exchange_nga.json")
    ppp_multiplier = exchange_rate / ppp_consumption
    gdp_multiplier = exchange_rate / ppp_gdp

    language_frame = sample[["salary_usd", "LanguageHaveWorkedWith"]].dropna().copy()
    language_frame["language"] = language_frame["LanguageHaveWorkedWith"].str.split(";")
    language_frame = language_frame.explode("language")
    language_frame["language"] = language_frame["language"].str.strip()
    language_frame = language_frame[language_frame["language"].ne("")]

    role_frame = sample[["salary_usd", "DevType"]].dropna().copy()
    role_frame["role"] = role_frame["DevType"].str.split(";")
    role_frame = role_frame.explode("role")
    role_frame["role"] = role_frame["role"].str.strip()
    role_frame = role_frame[role_frame["role"].ne("")]

    country = (
        sample.groupby("Country")["salary_usd"]
        .agg(["count", "median"])
        .reset_index()
        .rename(columns={"count": "n", "median": "median_usd"})
    )
    country = country[country["n"] >= MIN_COUNTRY_N].sort_values(
        "median_usd", ascending=False
    )
    country["ppp_adjusted_usd"] = np.nan
    country.loc[country["Country"] == "Nigeria", "ppp_adjusted_usd"] = (
        country.loc[country["Country"] == "Nigeria", "median_usd"] * ppp_multiplier
    )

    nigeria = sample[sample["Country"] == "Nigeria"]
    nigeria_median = float(nigeria["salary_usd"].median())
    global_median = float(sample["salary_usd"].median())

    sample_summary = pd.DataFrame(
        [
            ("survey_rows", len(raw)),
            ("salary_rows_after_filters", len(sample)),
            ("nigeria_salary_rows", len(nigeria)),
            ("global_median_usd", global_median),
            ("nigeria_median_usd", nigeria_median),
            ("nigeria_median_ppp_usd", nigeria_median * ppp_multiplier),
            ("ppp_multiplier", ppp_multiplier),
            ("gdp_ppp_multiplier", gdp_multiplier),
            ("ppp_year", ppp_year),
            ("exchange_year", exchange_year),
            ("min_salary_usd", MIN_SALARY),
            ("max_salary_usd", MAX_SALARY),
        ],
        columns=["metric", "value"],
    )
    ppp_inputs = pd.DataFrame(
        [
            ("Household consumption PPP factor", ppp_year, ppp_consumption, ppp_multiplier),
            ("GDP PPP factor", gdp_ppp_year, ppp_gdp, gdp_multiplier),
            ("Official exchange rate", exchange_year, exchange_rate, np.nan),
        ],
        columns=["indicator", "year", "value", "salary_multiplier"],
    )

    language = summarize(language_frame, "language", MIN_GROUP_N)
    role = summarize(role_frame, "role", MIN_GROUP_N)
    experience = summarize(sample, "experience_band", 50)
    remote = summarize(sample, "remote_group", 50)
    country.to_csv(PROCESSED / "country_summary.csv", index=False)

    language.to_csv(PROCESSED / "language_summary.csv", index=False)
    role.to_csv(PROCESSED / "role_summary.csv", index=False)
    experience.to_csv(PROCESSED / "experience_summary.csv", index=False)
    remote.to_csv(PROCESSED / "remote_summary.csv", index=False)
    sample_summary.to_csv(PROCESSED / "sample_summary.csv", index=False)
    ppp_inputs.to_csv(PROCESSED / "ppp_inputs.csv", index=False)
    sample[
        [
            "ResponseId",
            "Country",
            "salary_usd",
            "remote_group",
            "work_exp",
            "experience_band",
            "DevType",
        ]
    ].to_csv(PROCESSED / "salary_sample.csv", index=False)

    print(f"Salary sample: {len(sample):,} respondents; Nigeria: {len(nigeria):,}")
    print(f"Global median: ${global_median:,.0f}; Nigeria median: ${nigeria_median:,.0f}")
    print(f"Nigeria PPP median: ${nigeria_median * ppp_multiplier:,.0f}")
    print(f"Languages kept: {len(language)}; roles kept: {len(role)}")
    print(f"PPP data year: {ppp_year}; exchange-rate year: {exchange_year}")


if __name__ == "__main__":
    main()
