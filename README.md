# What Do Tech Workers Earn?

A compensation analysis of the 2025 Stack Overflow Developer Survey, comparing pay by language, role, experience and remote arrangement, with a Nigeria-focused PPP adjustment.

## Research question

Which languages, roles and remote arrangements command the highest pay, and how does Nigeria compare globally?

## Headline findings

- The cleaned sample contains **19,262** salary responses, including **50** from Nigeria.
- The global median is **$80k**; Nigeria's median is **$3.7k** nominal.
- After household-consumption PPP adjustment, Nigeria's median is about **$17.5k** in international dollars.
- Engineering managers report the highest role median at **$135k**; Ruby has the highest language median at **$106k**.
- Remote respondents report a median of **$91k**, compared with **$50k** for in-person respondents.
- Median pay rises from **$30k** at 0–2 years of experience to **$109k** at 16+ years.

## What is in this project

- `src/fetch_data.py` downloads the official 2025 survey results and World Bank PPP data.
- `src/build_salary.py` cleans the salary sample and builds language, role, experience, remote and country summaries.
- `src/generate_figures.py` produces the salary charts with 95% bootstrap intervals.
- `src/build_dashboard.py` builds the standalone salary console dashboard and its GitHub Pages copy.
- `src/build_memo.py` generates the written analysis.
- `notes/data_notes.md` documents filters, PPP assumptions and limitations.

The dashboard can be opened locally from `dashboard/index.html`. The `docs/` folder contains the same dashboard for GitHub Pages.

## Method

The salary sample keeps respondents who report annual compensation between $100 and $1,000,000, are employed or independent contractors, and identify as developers by profession. Median confidence intervals use 1,000 bootstrap resamples.

The Nigeria PPP estimate uses the World Bank household-consumption PPP factor and official exchange rate for 2025:

```text
PPP-adjusted USD = nominal USD × official exchange rate ÷ household-consumption PPP factor
```

The GDP PPP factor is retained as a sensitivity check in `data/processed/ppp_inputs.csv`.

## Data dictionary

| Field | Use in this analysis |
|---|---|
| `ConvertedCompYearly` | Annual total compensation before taxes, converted to USD. |
| `Employment` | Filters the sample to employed respondents and independent contractors. |
| `MainBranch` | Filters the sample to respondents who are developers by profession. |
| `LanguageHaveWorkedWith` | Multi-select source for language medians. |
| `DevType` | Multi-select source for role medians. |
| `WorkExp` | Groups respondents into experience bands. |
| `RemoteWork` | Maps respondents to remote, hybrid or in-person work. |
| `Country` | Groups country medians, including the Nigeria benchmark. |

## Reproduction

```bash
pip install -r requirements.txt
py -3 src/fetch_data.py
py -3 src/build_salary.py
py -3 src/generate_figures.py
py -3 src/build_dashboard.py
py -3 src/build_memo.py
```

## Sources

- 2025 Stack Overflow Developer Survey, official public results.
- World Bank: household-consumption PPP conversion factor, GDP PPP conversion factor and official exchange rate for Nigeria.

The survey is self-selected, the Nigeria sub-sample is small, and the language and role groups overlap. The results are descriptive, not causal. See [data notes](notes/data_notes.md) for the full caveats.

## Citation

If you use this analysis, cite it using the metadata in `CITATION.cff`.
