from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"


def money(value: float) -> str:
    if value >= 1_000_000:
        return f"${value / 1_000_000:.1f}m"
    if value >= 10_000:
        return f"${value / 1_000:.0f}k"
    if value >= 1_000:
        return f"${value / 1_000:.1f}k"
    return f"${value:,.0f}"


def ranking_table(frame: pd.DataFrame, label: str, top: int = 6) -> str:
    lines = [f"| {label} | Responses | Median | 95% CI |", "|---|---:|---:|---:|"]
    for _, row in frame.head(top).iterrows():
        lines.append(
            f"| {row['group']} | {int(row['n']):,} | {money(float(row['median_usd']))} | "
            f"{money(float(row['ci_low_usd']))}-{money(float(row['ci_high_usd']))} |"
        )
    return "\n".join(lines)


def main() -> None:
    summary = pd.read_csv(PROCESSED / "sample_summary.csv").set_index("metric")["value"]
    language = pd.read_csv(PROCESSED / "language_summary.csv")
    role = pd.read_csv(PROCESSED / "role_summary.csv")
    experience = pd.read_csv(PROCESSED / "experience_summary.csv").set_index("group")
    remote = pd.read_csv(PROCESSED / "remote_summary.csv").set_index("group")

    salary_n = int(summary["salary_rows_after_filters"])
    nigeria_n = int(summary["nigeria_salary_rows"])
    global_median = float(summary["global_median_usd"])
    nigeria_median = float(summary["nigeria_median_usd"])
    nigeria_ppp = float(summary["nigeria_median_ppp_usd"])
    ppp_year = int(summary["ppp_year"])
    ppp_multiplier = float(summary["ppp_multiplier"])
    nominal_ratio = nigeria_median / global_median * 100
    ppp_ratio = nigeria_ppp / global_median * 100
    remote_gap = float(remote.loc["Remote", "median_usd"] - remote.loc["In-person", "median_usd"])

    memo = f"""# What Do Tech Workers Earn?

## Headline

Median annual compensation in the cleaned 2025 survey sample is **{money(global_median)}**. The highest role median belongs to **{role.iloc[0]['group']}** at **{money(float(role.iloc[0]['median_usd']))}**, while the highest language median belongs to **{language.iloc[0]['group']}** at **{money(float(language.iloc[0]['median_usd']))}**. Experience and work arrangement are also associated with large differences in reported pay.

The geographic gap is much larger. Nigeria's median is **{money(nigeria_median)}** nominal, compared with the global median of {money(global_median)}. Adjusted for household-consumption purchasing power, Nigeria's median is about **{money(nigeria_ppp)}** in international dollars, or **{ppp_ratio:.1f}%** of the global median.

## Sample

The analysis keeps **{salary_n:,}** salary responses from the public 2025 Stack Overflow Developer Survey. Respondents are retained when they report annual compensation between $100 and $1,000,000, are employed or independent contractors, and identify as developers by profession. The Nigeria group contains **{nigeria_n}** respondents.

This is a self-selected sample. It is useful for describing pay patterns among survey respondents, not for estimating the pay of every developer.

## Language stacks

![Median salary by language](figures/language_median.png)

{ranking_table(language, "Language")}

Older and specialised stacks such as Ruby, Scala and Erlang sit near the top of the language ranking. That does not mean learning one language causes a salary increase. Language use is correlated with seniority, role, employer country and the type of company that adopts the stack.

## Roles and experience

![Median salary by role](figures/role_median.png)

{ranking_table(role, "Role")}

Leadership and specialist roles sit above general application development. Engineering managers report a median of **{money(float(role.set_index('group').loc['Engineering manager', 'median_usd']))}**, compared with **{money(float(role.set_index('group').loc['Developer, back-end', 'median_usd']))}** for back-end developers.

![Median salary by experience](figures/experience_median.png)

Median pay rises from **{money(float(experience.loc['0-2 years', 'median_usd']))}** in the 0-2 year band to **{money(float(experience.loc['16+ years', 'median_usd']))}** at 16+ years. The experience gradient is one of the most consistent patterns in the data.

## Remote work

![Median salary by remote arrangement](figures/remote_median.png)

Remote respondents report a median of **{money(float(remote.loc['Remote', 'median_usd']))}**, compared with **{money(float(remote.loc['Hybrid', 'median_usd']))}** for hybrid and **{money(float(remote.loc['In-person', 'median_usd']))}** for in-person work. The remote median is **{money(remote_gap)}** above the in-person median.

This comparison is descriptive. Remote work is not randomly assigned, and the groups differ in seniority, country, role and employer type. The chart does not identify the causal effect of remote work on pay.

## Nigeria and PPP

![Nigeria versus global median](figures/nigeria_vs_global.png)

At the official 2025 exchange rate, Nigeria's median is **{money(nigeria_median)}**, or **{nominal_ratio:.1f}%** of the global median. The World Bank household-consumption PPP factor for {ppp_year} implies a multiplier of **{ppp_multiplier:.2f}×**, producing an international-dollar estimate of about **{money(nigeria_ppp)}**.

PPP narrows the gap but does not close it. The adjusted Nigerian median remains about **{ppp_ratio:.1f}%** of the global median. The estimate is based on only {nigeria_n} responses, so it should be treated as directional rather than precise.

![Selected country medians](figures/country_median.png)

## Caveats

- The survey is self-selected and over-represents highly engaged Stack Overflow users.
- The Nigeria salary sample is small, and country-level rankings are sensitive to who responded.
- Salaries are nominal USD converted at a single exchange rate. PPP adjustment is an approximation for purchasing power, not take-home pay.
- Language and role categories overlap because respondents can select more than one.
- Country mix, seniority, industry and company size are not controlled in the group medians.
- No causal claim is made about languages, roles, experience or remote work.

## Method

The analysis uses the official 2025 Stack Overflow Developer Survey public results, fielded from 29 May to 23 June 2025. Nominal salaries use `ConvertedCompYearly`. PPP uses World Bank household-consumption PPP and official exchange rate data for Nigeria. Confidence intervals are 95% percentile bootstrap intervals for the median.

Full definitions and filters are in [data notes](../notes/data_notes.md).

## Reproduction

```bash
pip install -r requirements.txt
py -3 src/fetch_data.py
py -3 src/build_salary.py
py -3 src/generate_figures.py
py -3 src/build_dashboard.py
py -3 src/build_memo.py
```
"""
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "memo.md").write_text(memo, encoding="utf-8")
    print("Wrote reports/memo.md")


if __name__ == "__main__":
    main()
