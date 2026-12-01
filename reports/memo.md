# What Do Tech Workers Earn?

## Headline

Median annual compensation in the cleaned 2025 survey sample is **$80k**. The highest role median belongs to **Engineering manager** at **$135k**, while the highest language median belongs to **Ruby** at **$106k**. Experience and work arrangement are also associated with large differences in reported pay.

The geographic gap is much larger. Nigeria's median is **$3.7k** nominal, compared with the global median of $80k. Adjusted for household-consumption purchasing power, Nigeria's median is about **$17.5k** in international dollars, or **21.9%** of the global median.

## Sample

The analysis keeps **19,262** salary responses from the public 2025 Stack Overflow Developer Survey. Respondents are retained when they report annual compensation between $100 and $1,000,000, are employed or independent contractors, and identify as developers by profession. The Nigeria group contains **50** respondents.

This is a self-selected sample. It is useful for describing pay patterns among survey respondents, not for estimating the pay of every developer.

## Language stacks

![Median salary by language](figures/language_median.png)

| Language | Responses | Median | 95% CI |
|---|---:|---:|---:|
| Ruby | 1,309 | $106k | $101k-$111k |
| Scala | 508 | $104k | $94k-$116k |
| Erlang | 261 | $104k | $93k-$110k |
| Lisp | 321 | $104k | $93k-$115k |
| Perl | 591 | $102k | $97k-$109k |
| Elixir | 524 | $101k | $98k-$109k |

Older and specialised stacks such as Ruby, Scala and Erlang sit near the top of the language ranking. That does not mean learning one language causes a salary increase. Language use is correlated with seniority, role, employer country and the type of company that adopts the stack.

## Roles and experience

![Median salary by role](figures/role_median.png)

| Role | Responses | Median | 95% CI |
|---|---:|---:|---:|
| Engineering manager | 496 | $135k | $121k-$140k |
| Senior executive (C-suite, VP, etc.) | 197 | $126k | $113k-$140k |
| Cloud infrastructure engineer | 194 | $109k | $96k-$118k |
| Architect, software or solutions | 1,350 | $100k | $97k-$104k |
| Founder, technology or otherwise | 126 | $100k | $82k-$117k |
| Other (please specify): | 307 | $95k | $87k-$104k |

Leadership and specialist roles sit above general application development. Engineering managers report a median of **$135k**, compared with **$81k** for back-end developers.

![Median salary by experience](figures/experience_median.png)

Median pay rises from **$30k** in the 0-2 year band to **$109k** at 16+ years. The experience gradient is one of the most consistent patterns in the data.

## Remote work

![Median salary by remote arrangement](figures/remote_median.png)

Remote respondents report a median of **$91k**, compared with **$79k** for hybrid and **$50k** for in-person work. The remote median is **$41k** above the in-person median.

This comparison is descriptive. Remote work is not randomly assigned, and the groups differ in seniority, country, role and employer type. The chart does not identify the causal effect of remote work on pay.

## Nigeria and PPP

![Nigeria versus global median](figures/nigeria_vs_global.png)

At the official 2025 exchange rate, Nigeria's median is **$3.7k**, or **4.6%** of the global median. The World Bank household-consumption PPP factor for 2025 implies a multiplier of **4.77x**, producing an international-dollar estimate of about **$17.5k**.

PPP narrows the gap but does not close it. The adjusted Nigerian median remains about **21.9%** of the global median. The estimate is based on only 50 responses, so it should be treated as directional rather than precise.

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
