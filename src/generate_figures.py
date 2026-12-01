from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"

TEAL = "#0f766e"
CORAL = "#e11d48"
SLATE = "#334155"
GOLD = "#d97706"
LIGHT = "#f8fafc"

plt.rcParams.update(
    {
        "font.family": "Segoe UI",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "figure.facecolor": "#ffffff",
        "axes.facecolor": "#ffffff",
    }
)


def save(fig: plt.Figure, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / name, dpi=160, bbox_inches="tight")
    plt.close(fig)


def money(value: float) -> str:
    if value >= 1_000_000:
        return f"${value / 1_000_000:.1f}m"
    if value >= 20_000:
        return f"${value / 1_000:.0f}k"
    if value >= 1_000:
        return f"${value / 1_000:.1f}k"
    return f"${value:,.0f}"


def median_bars(
    frame: pd.DataFrame,
    title: str,
    subtitle: str,
    name: str,
    top: int,
    color: str,
    source: str,
) -> None:
    data = frame.head(top).sort_values("median_usd")
    labels = [f"{row['group']}  (n={int(row['n']):,})" for _, row in data.iterrows()]
    y = np.arange(len(data))
    fig, ax = plt.subplots(figsize=(11, max(5.5, len(data) * 0.43)))
    ax.barh(y, data["median_usd"], color=color, height=0.66)
    ax.errorbar(
        data["median_usd"],
        y,
        xerr=[data["median_usd"] - data["ci_low_usd"], data["ci_high_usd"] - data["median_usd"]],
        fmt="none",
        ecolor=SLATE,
        elinewidth=1,
        capsize=3,
    )
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_title(title, fontsize=15, pad=18)
    ax.text(0, 1.01, subtitle, transform=ax.transAxes, fontsize=10, color="#64748b")
    ax.set_xlabel("Median annual compensation (USD)")
    ax.xaxis.set_major_formatter(lambda value, position: money(value))
    ax.grid(axis="x", alpha=0.18)
    ax.set_xlim(0, float(data["ci_high_usd"].max()) * 1.12)
    fig.text(0.01, 0.02, source, fontsize=8, color="#64748b")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, name)


def ordered_bars(
    frame: pd.DataFrame,
    order: list[str],
    title: str,
    subtitle: str,
    name: str,
    color_map: dict[str, str],
    source: str,
) -> None:
    data = frame.set_index("group").loc[order].reset_index()
    y = np.arange(len(data))
    colors = [color_map.get(label, TEAL) for label in data["group"]]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.barh(y, data["median_usd"], color=colors, height=0.62)
    ax.errorbar(
        data["median_usd"],
        y,
        xerr=[data["median_usd"] - data["ci_low_usd"], data["ci_high_usd"] - data["median_usd"]],
        fmt="none",
        ecolor=SLATE,
        elinewidth=1,
        capsize=3,
    )
    for index, row in data.iterrows():
        ax.text(
            row["ci_high_usd"] + 1300,
            index,
            f"{money(row['median_usd'])}  (n={int(row['n']):,})",
            va="center",
            fontsize=9,
            color="#334155",
        )
    ax.set_yticks(y)
    ax.set_yticklabels(data["group"], fontsize=10)
    ax.set_title(title, fontsize=15, pad=18)
    ax.text(0, 1.01, subtitle, transform=ax.transAxes, fontsize=10, color="#64748b")
    ax.set_xlabel("Median annual compensation (USD)")
    ax.xaxis.set_major_formatter(lambda value, position: money(value))
    ax.set_xlim(0, float(data["ci_high_usd"].max()) * 1.25)
    ax.grid(axis="x", alpha=0.18)
    fig.text(0.01, 0.02, source, fontsize=8, color="#64748b")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, name)


def nigeria_comparison(summary: pd.DataFrame, name: str) -> None:
    values = summary.set_index("metric")["value"]
    global_median = float(values["global_median_usd"])
    nigeria_nominal = float(values["nigeria_median_usd"])
    nigeria_ppp = float(values["nigeria_median_ppp_usd"])
    labels = ["Global median", "Nigeria, nominal USD", "Nigeria, PPP-adjusted"]
    numbers = [global_median, nigeria_nominal, nigeria_ppp]
    colors = [SLATE, CORAL, TEAL]
    y = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.barh(y, numbers, color=colors, height=0.56)
    ax.set_xscale("log")
    for index, value in enumerate(numbers):
        ax.text(value * 1.08, index, money(value), va="center", fontsize=12, fontweight="bold")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xlabel("Median annual compensation (USD, log scale)")
    ax.set_title("Nigeria's nominal and PPP-adjusted salary gap", fontsize=15, pad=18)
    ax.text(
        0,
        1.01,
        "PPP uses World Bank household-consumption prices and the 2025 official exchange rate.",
        transform=ax.transAxes,
        fontsize=10,
        color="#64748b",
    )
    ax.set_xlim(1_000, global_median * 2.2)
    ax.grid(axis="x", alpha=0.18)
    fig.text(0.01, 0.02, "Source: 2025 Stack Overflow Developer Survey; World Bank.", fontsize=8, color="#64748b")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, name)


def country_comparison(country: pd.DataFrame, name: str) -> None:
    wanted = [
        "United States of America",
        "Switzerland",
        "United Kingdom of Great Britain and Northern Ireland",
        "Germany",
        "Canada",
        "Australia",
        "India",
        "Brazil",
        "South Africa",
        "Nigeria",
    ]
    data = country[country["Country"].isin(wanted)].copy()
    data["label"] = data["Country"].replace(
        {
            "United States of America": "United States",
            "United Kingdom of Great Britain and Northern Ireland": "United Kingdom",
        }
    )
    data = data.sort_values("median_usd")
    y = np.arange(len(data))
    colors = [CORAL if label == "Nigeria" else TEAL for label in data["label"]]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(y, data["median_usd"], color=colors, height=0.62)
    for index, row in data.iterrows():
        ax.text(
            row["median_usd"] * 1.07,
            index,
            f"{money(row['median_usd'])}  (n={int(row['n']):,})",
            va="center",
            fontsize=9,
        )
    ax.set_xscale("log")
    ax.set_yticks(y)
    ax.set_yticklabels(data["label"], fontsize=10)
    ax.set_xlabel("Median annual compensation (USD, log scale)")
    ax.set_title("Median pay across selected countries", fontsize=15, pad=18)
    ax.text(
        0,
        1.01,
        "Countries shown have at least 50 salary responses. Nigeria is highlighted.",
        transform=ax.transAxes,
        fontsize=10,
        color="#64748b",
    )
    ax.set_xlim(1_000, float(data["median_usd"].max()) * 2.2)
    ax.grid(axis="x", alpha=0.18)
    fig.text(0.01, 0.02, "Source: 2025 Stack Overflow Developer Survey.", fontsize=8, color="#64748b")
    fig.subplots_adjust(left=0.27, right=0.98, top=0.82, bottom=0.16)
    save(fig, name)


def main() -> None:
    summary = pd.read_csv(PROCESSED / "sample_summary.csv")
    language = pd.read_csv(PROCESSED / "language_summary.csv")
    role = pd.read_csv(PROCESSED / "role_summary.csv")
    experience = pd.read_csv(PROCESSED / "experience_summary.csv")
    remote = pd.read_csv(PROCESSED / "remote_summary.csv")
    country = pd.read_csv(PROCESSED / "country_summary.csv")

    median_bars(
        language,
        "Languages linked to the highest median pay",
        "Groups with at least 100 salary responses; bars show 95% bootstrap intervals.",
        "language_median.png",
        15,
        TEAL,
        "Source: 2025 Stack Overflow Developer Survey. Language use is multi-select.",
    )
    median_bars(
        role,
        "Roles with the highest median pay",
        "Groups with at least 100 salary responses; bars show 95% bootstrap intervals.",
        "role_median.png",
        15,
        GOLD,
        "Source: 2025 Stack Overflow Developer Survey. Role categories overlap.",
    )
    ordered_bars(
        experience,
        ["0-2 years", "3-5 years", "6-10 years", "11-15 years", "16+ years"],
        "Pay rises steadily with professional experience",
        "Median annual compensation and 95% bootstrap intervals.",
        "experience_median.png",
        {"0-2 years": "#fecdd3", "3-5 years": "#fda4af", "6-10 years": "#fb7185", "11-15 years": "#e11d48", "16+ years": "#9f1239"},
        "Source: 2025 Stack Overflow Developer Survey.",
    )
    ordered_bars(
        remote,
        ["Remote", "Hybrid", "In-person"],
        "Remote workers report the highest median pay",
        "Median annual compensation and 95% bootstrap intervals.",
        "remote_median.png",
        {"Remote": TEAL, "Hybrid": "#5eead4", "In-person": "#99f6e4"},
        "Source: 2025 Stack Overflow Developer Survey.",
    )
    nigeria_comparison(summary, "nigeria_vs_global.png")
    country_comparison(country, "country_median.png")
    print("Wrote six salary figures to reports/figures")


if __name__ == "__main__":
    main()
