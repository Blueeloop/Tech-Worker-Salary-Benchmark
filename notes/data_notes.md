# Data notes

## Survey

The analysis uses the official 2025 Stack Overflow Developer Survey public results file.

- Results: `https://github.com/StackExchange/Survey/tree/main/packages/archive/2025`
- Data download: `https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/2025/results.csv`
- Survey field period: 29 May to 23 June 2025.
- Public results: 49,009 responses from 177 countries.
- Salary field: `ConvertedCompYearly`, annual total compensation before taxes, converted to USD using the 25 June 2025 exchange rate.

The 2026 survey results are visible on the public site, but the 2026 public data file has not been released. The repository placeholder is not usable, so this project uses the latest complete public dataset.

## PPP adjustment

Nominal salaries are in USD. For Nigeria, a PPP-adjusted estimate is also reported as international dollars using World Bank annual data:

- `PA.NUS.PRVT.PP`: PPP conversion factor for household final consumption expenditure.
- `PA.NUS.FCRF`: official exchange rate, local currency per US dollar.

Formula:

```text
PPP-adjusted USD = nominal USD × official exchange rate ÷ household-consumption PPP factor
```

Household-consumption PPP is used because salaries are being compared for their purchasing power over household consumption, not for whole-economy output. The GDP PPP factor is retained in the processed data as a sensitivity check.

For 2025, the World Bank household-consumption PPP factor is 318.06 and the official exchange rate is 1,518.38 naira per US dollar. That gives a salary multiplier of 4.77x. The GDP PPP factor would give 7.79x; the dashboard uses the more conservative household-consumption adjustment.

## Salary sample

The cleaned salary sample keeps respondents who:

- report `ConvertedCompYearly` between $100 and $1,000,000;
- are employed or working as independent contractors/freelancers;
- identify as developers by profession.

The main sample contains 19,262 salary responses. Nigeria contributes 50 responses. The exact filters and retained row count are written to `data/processed/sample_summary.csv`.

## Definitions

- **Median:** the 50th percentile of annual nominal USD compensation.
- **Confidence interval:** a 95% percentile bootstrap interval for the median, resampling respondents within each group.
- **Language:** a respondent may appear in more than one language group because survey language use is multi-select.
- **Experience band:** based on self-reported professional work experience.
- **Remote arrangement:** the survey's `RemoteWork` categories, grouped into remote, hybrid and in-person.

## Watch-outs

- The survey is self-selected. Respondents are not a random sample of all developers.
- Nigeria has a small salary sub-sample, so country-level estimates are fragile.
- Language and role groups overlap; the medians are descriptive, not causal.
- Salaries are nominal USD converted at one exchange rate. Local inflation and exchange-rate movements are not captured.
- PPP adjustment is an approximation. It does not account for taxes, benefits, informal work or differences in job quality.
- Small groups are shown with sample sizes and are suppressed in the dashboard when the sample is below the stated threshold.
