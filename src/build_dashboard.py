from __future__ import annotations

from html import escape
from pathlib import Path
from shutil import copy2
from string import Template

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"
DASHBOARD = ROOT / "dashboard"
DOCS = ROOT / "docs"

CHARTS = [
    "language_median.png",
    "role_median.png",
    "experience_median.png",
    "remote_median.png",
    "nigeria_vs_global.png",
    "country_median.png",
]

STYLES = """* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: Segoe UI, Arial, sans-serif;
  color: #e8edf7;
  background: #0b1020;
}
a { color: inherit; text-decoration: none; }
.topbar {
  position: sticky;
  top: 0;
  z-index: 20;
  background: rgba(11, 16, 32, .88);
  border-bottom: 1px solid #1e293b;
  backdrop-filter: blur(14px);
}
.topbar-inner {
  max-width: 1280px;
  margin: 0 auto;
  padding: 13px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 22px;
}
.brand { display: flex; align-items: center; gap: 11px; }
.mark {
  width: 35px;
  height: 35px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: #a3e635;
  color: #0b1020;
  font-family: Consolas, monospace;
  font-weight: 900;
  font-size: 13px;
}
.brand strong { display: block; font-size: 13px; letter-spacing: .01em; }
.brand small { display: block; color: #7f8daa; font-size: 10px; margin-top: 2px; }
nav { display: flex; gap: 21px; color: #94a3b8; font-size: 10px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; }
nav a:hover { color: #a3e635; }
.shell { max-width: 1280px; margin: 0 auto; padding: 22px 24px 44px; }
.hero {
  border: 1px solid #22304a;
  border-radius: 18px;
  background: linear-gradient(145deg, #101a31, #0b1020 62%);
  padding: 28px 30px;
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(350px, .85fr);
  gap: 30px;
}
.tag {
  display: inline-block;
  padding: 6px 10px;
  border-radius: 5px;
  background: #1a2b1a;
  border: 1px solid #365314;
  color: #bef264;
  font-family: Consolas, monospace;
  font-size: 10px;
  letter-spacing: .06em;
  text-transform: uppercase;
}
.hero h1 { margin: 14px 0 10px; font-size: clamp(28px, 3.6vw, 44px); line-height: 1.05; letter-spacing: -.03em; }
.hero p { margin: 0; color: #9aa8c2; font-size: 14px; line-height: 1.7; max-width: 660px; }
.terminal {
  border: 1px solid #25324a;
  border-radius: 12px;
  background: #070c18;
  overflow: hidden;
  font-family: Consolas, monospace;
}
.terminal-head {
  display: flex;
  gap: 6px;
  padding: 10px 12px;
  border-bottom: 1px solid #1e293b;
  background: #0d1425;
}
.dot { width: 7px; height: 7px; border-radius: 50%; background: #334155; }
.dot.live { background: #a3e635; }
.terminal-body { padding: 14px 16px; display: grid; gap: 12px; }
.line { display: flex; justify-content: space-between; gap: 12px; align-items: baseline; }
.line span { color: #8693ad; font-size: 10px; letter-spacing: .05em; text-transform: uppercase; }
.line strong { color: #f8fafc; font-size: 18px; }
.line strong.lime { color: #a3e635; }
.line strong.rose { color: #fb7185; }
.sample-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 14px 0 0;
}
.chip {
  border: 1px solid #22304a;
  border-radius: 8px;
  background: #111a2e;
  padding: 9px 12px;
  color: #a3adc2;
  font-size: 10px;
}
.chip strong { color: #f8fafc; font-family: Consolas, monospace; }
.section { margin-top: 24px; }
.section-head { display: flex; justify-content: space-between; align-items: flex-end; gap: 18px; margin-bottom: 12px; }
.section-head h2 { margin: 0; font-size: 18px; letter-spacing: -.01em; }
.section-head p { margin: 4px 0 0; color: #7f8daa; font-size: 11px; }
.mono-tag {
  flex-shrink: 0;
  padding: 5px 9px;
  border: 1px solid #334155;
  border-radius: 5px;
  color: #94a3b8;
  font-family: Consolas, monospace;
  font-size: 9px;
  letter-spacing: .05em;
  text-transform: uppercase;
}
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.card {
  border: 1px solid #22304a;
  border-radius: 14px;
  background: #10182b;
  padding: 18px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, .18);
}
.card h3 { margin: 0; font-size: 14px; }
.card p { color: #8d9ab4; font-size: 11px; line-height: 1.6; }
.chart-frame {
  margin-top: 12px;
  padding: 8px;
  border: 1px solid #1d2940;
  border-radius: 10px;
  background: #ffffff;
  overflow: hidden;
}
.chart-frame img { display: block; width: 100%; max-height: 420px; object-fit: contain; }
.chart-frame.wide img { max-height: 480px; }
.chart-frame.dark { background: #0d1425; }
.highlight {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(300px, .85fr);
  gap: 16px;
}
.metric-board { display: grid; gap: 10px; }
.metric {
  border: 1px solid #22304a;
  border-radius: 10px;
  background: #0d1425;
  padding: 14px 15px;
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 8px;
  align-items: baseline;
}
.metric span { color: #8693ad; font-size: 10px; text-transform: uppercase; letter-spacing: .08em; }
.metric strong { font-family: Consolas, monospace; font-size: 22px; color: #a3e635; }
.metric small { grid-column: 1 / -1; color: #6f7d98; font-size: 10px; line-height: 1.5; }
.caveats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.caveat { border-top: 3px solid #a3e635; }
.caveat strong { display: block; margin-bottom: 7px; font-size: 12px; color: #f8fafc; }
.caveat p { margin: 0; }
.lookup { border-left: 4px solid #fb7185; }
.lookup p { color: #cbd5e1; font-size: 12px; }
table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 11px; }
th { text-align: left; color: #6f7d98; font-size: 9px; letter-spacing: .1em; text-transform: uppercase; padding: 0 8px 8px 0; border-bottom: 1px solid #22304a; }
td { padding: 8px 8px 8px 0; border-bottom: 1px solid #1a253a; }
td.num { text-align: right; font-family: Consolas, monospace; color: #a3e635; white-space: nowrap; }
footer { margin-top: 24px; padding-top: 15px; border-top: 1px solid #1e293b; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 10px; color: #6f7d98; font-size: 10px; }
@media (max-width: 980px) {
  .hero, .highlight { grid-template-columns: 1fr; }
  .caveats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 760px) {
  nav { display: none; }
  .grid { grid-template-columns: 1fr; }
  .shell, .topbar-inner { padding-left: 14px; padding-right: 14px; }
  .hero { padding: 22px; }
}
@media (max-width: 560px) {
  .caveats { grid-template-columns: 1fr; }
  .section-head { align-items: flex-start; flex-direction: column; }
}
"""


def money(value: float) -> str:
    if value >= 1_000_000:
        return f"${value / 1_000_000:.1f}m"
    if value >= 10_000:
        return f"${value / 1_000:.0f}k"
    if value >= 1_000:
        return f"${value / 1_000:.1f}k"
    return f"${value:,.0f}"


def main() -> None:
    DASHBOARD.mkdir(exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    (DASHBOARD / "dashboard.css").write_text(STYLES, encoding="utf-8")
    (DOCS / "dashboard.css").write_text(STYLES, encoding="utf-8")

    summary = pd.read_csv(PROCESSED / "sample_summary.csv").set_index("metric")["value"]
    language = pd.read_csv(PROCESSED / "language_summary.csv")
    role = pd.read_csv(PROCESSED / "role_summary.csv")
    experience = pd.read_csv(PROCESSED / "experience_summary.csv").set_index("group")
    remote = pd.read_csv(PROCESSED / "remote_summary.csv").set_index("group")
    country = pd.read_csv(PROCESSED / "country_summary.csv").set_index("Country")

    global_median = float(summary["global_median_usd"])
    nigeria_median = float(summary["nigeria_median_usd"])
    nigeria_ppp = float(summary["nigeria_median_ppp_usd"])
    salary_n = int(summary["salary_rows_after_filters"])
    nigeria_n = int(summary["nigeria_salary_rows"])
    ppp_year = int(summary["ppp_year"])
    ppp_multiplier = float(summary["ppp_multiplier"])

    top_language = language.iloc[0]
    top_role = role.iloc[0]
    remote_gap = float(remote.loc["Remote", "median_usd"] - remote.loc["In-person", "median_usd"])
    nominal_ratio = nigeria_median / global_median * 100
    ppp_ratio = nigeria_ppp / global_median * 100

    language_rows = "".join(
        "<tr><td>{name}</td><td class='num'>{n:,}</td><td class='num'>{median}</td></tr>".format(
            name=escape(str(row["group"])),
            n=int(row["n"]),
            median=money(float(row["median_usd"])),
        )
        for _, row in language.head(8).iterrows()
    )
    role_rows = "".join(
        "<tr><td>{name}</td><td class='num'>{n:,}</td><td class='num'>{median}</td></tr>".format(
            name=escape(str(row["group"])),
            n=int(row["n"]),
            median=money(float(row["median_usd"])),
        )
        for _, row in role.head(8).iterrows()
    )

    for chart in CHARTS:
        copy2(FIGURES / chart, DASHBOARD / chart)
        copy2(FIGURES / chart, DOCS / chart)

    html = Template(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>What Do Tech Workers Earn? | Salary Console</title>
<link rel="stylesheet" href="dashboard.css">
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <span class="mark">$$</span>
      <div><strong>Salary Console</strong><small>2025 developer survey · annual compensation</small></div>
    </div>
    <nav>
      <a href="#market">Market</a>
      <a href="#stacks">Stacks</a>
      <a href="#roles">Roles</a>
      <a href="#nigeria">Nigeria</a>
      <a href="#caveats">Caveats</a>
    </nav>
  </div>
</header>

<div class="shell">
  <section class="hero">
    <div>
      <span class="tag">Compensation ledger</span>
      <h1>What Do Tech Workers Earn?</h1>
      <p>Pay varies sharply by role, experience and work arrangement. The bigger divide is geography: Nigeria's median salary is a small fraction of the global median in nominal USD, and still well below it after a purchasing-power adjustment.</p>
      <div class="sample-strip">
        <span class="chip"><strong>$salary_n</strong> salary responses</span>
        <span class="chip"><strong>$nigeria_n</strong> Nigeria responses</span>
        <span class="chip"><strong>$ppp_year</strong> PPP year</span>
        <span class="chip">before taxes · nominal USD</span>
      </div>
    </div>
    <div class="terminal">
      <div class="terminal-head"><span class="dot"></span><span class="dot"></span><span class="dot live"></span></div>
      <div class="terminal-body">
        <div class="line"><span>Global median</span><strong>$global_median</strong></div>
        <div class="line"><span>Nigeria nominal</span><strong class="rose">$nigeria_median</strong></div>
        <div class="line"><span>Nigeria PPP-adjusted</span><strong class="lime">$nigeria_ppp</strong></div>
        <div class="line"><span>PPP multiplier</span><strong>$ppp_multiplier</strong></div>
      </div>
    </div>
  </section>

  <section class="section" id="stacks">
    <div class="section-head">
      <div><h2>Language stacks</h2><p>Median pay among respondents who used each language, with sample sizes.</p></div>
      <span class="mono-tag">n ≥ 100</span>
    </div>
    <div class="grid">
      <article class="card" style="grid-column: 1 / -1">
        <h3>Higher medians cluster in older and specialised stacks</h3>
        <p>$language_note</p>
        <div class="chart-frame wide"><img src="language_median.png" alt="Median salary by programming language"></div>
      </article>
    </div>
  </section>

  <section class="section" id="roles">
    <div class="section-head">
      <div><h2>Role and experience</h2><p>Leadership and specialist roles sit above general application development.</p></div>
      <span class="mono-tag">n ≥ 100</span>
    </div>
    <div class="grid">
      <article class="card"><h3>Role medians</h3><p>$role_note</p><div class="chart-frame"><img src="role_median.png" alt="Median salary by developer role"></div></article>
      <article class="card"><h3>Experience premium</h3><p>Median pay rises from $entry_pay in the 0-2 year band to $senior_pay at 16+ years.</p><div class="chart-frame"><img src="experience_median.png" alt="Median salary by experience band"></div></article>
    </div>
  </section>

  <section class="section" id="market">
    <div class="section-head">
      <div><h2>Work arrangement</h2><p>Remote workers report the highest median, but role and country mix are not controlled.</p></div>
      <span class="mono-tag">Descriptive</span>
    </div>
    <div class="grid">
      <article class="card"><h3>Remote, hybrid and in-person</h3><p>The remote median is $remote_gap above in-person in this sample.</p><div class="chart-frame"><img src="remote_median.png" alt="Median salary by remote arrangement"></div></article>
      <article class="card lookup"><h3>Read this as a mix, not a treatment effect</h3><p>Remote work is not randomly assigned. Seniority, employer country, role and industry can all move together with work arrangement. The chart describes the sample; it does not isolate the effect of working remotely.</p>
        <table><thead><tr><th>Group</th><th class="num">N</th><th class="num">Median</th></tr></thead><tbody>
          <tr><td>Remote</td><td class="num">$remote_n</td><td class="num">$remote_pay</td></tr>
          <tr><td>Hybrid</td><td class="num">$hybrid_n</td><td class="num">$hybrid_pay</td></tr>
          <tr><td>In-person</td><td class="num">$person_n</td><td class="num">$person_pay</td></tr>
        </tbody></table>
      </article>
    </div>
  </section>

  <section class="section" id="nigeria">
    <div class="section-head">
      <div><h2>Nigeria vs the global market</h2><p>Nominal USD and a household-consumption PPP adjustment.</p></div>
      <span class="mono-tag">n = $nigeria_n</span>
    </div>
    <div class="highlight">
      <article class="card"><h3>Nominal and PPP-adjusted medians</h3><p>$nigeria_note</p><div class="chart-frame"><img src="nigeria_vs_global.png" alt="Nigeria salary compared with global median"></div></article>
      <aside class="card"><h3>How large is the gap?</h3><div class="metric-board">
        <div class="metric"><span>Nominal vs global</span><strong>$nominal_ratio%</strong><small>Nigeria's median as a share of the global median.</small></div>
        <div class="metric"><span>PPP-adjusted vs global</span><strong>$ppp_ratio%</strong><small>After adjusting for household-consumption prices.</small></div>
        <div class="metric"><span>Nigeria sample</span><strong>$nigeria_n</strong><small>Small sample: treat the estimate as directional.</small></div>
      </div></aside>
    </div>
    <article class="card" style="margin-top:16px"><h3>Selected country medians</h3><div class="chart-frame wide"><img src="country_median.png" alt="Median salary by selected country"></div></article>
  </section>

  <section class="section" id="caveats">
    <div class="section-head">
      <div><h2>Caveats that change the reading</h2><p>The survey is useful, but it is not a payroll census.</p></div>
      <span class="mono-tag">Limits</span>
    </div>
    <div class="caveats">
      <article class="card caveat"><strong>Self-selection</strong><p>Respondents opt in through Stack Overflow channels. Highly engaged developers are over-represented.</p></article>
      <article class="card caveat"><strong>Small Nigeria sample</strong><p>Only $nigeria_n Nigeria responses survive the salary filters. State-level or role-level splits are not reliable.</p></article>
      <article class="card caveat"><strong>Nominal vs PPP</strong><p>The survey converts pay at one exchange rate. PPP is an approximation for purchasing power, not take-home pay.</p></article>
      <article class="card caveat"><strong>Overlapping groups</strong><p>Languages and roles are multi-select. A respondent can appear in several groups, and country mix is not controlled.</p></article>
    </div>
  </section>

  <section class="section">
    <div class="grid">
      <article class="card"><h3>Top language medians</h3><table><thead><tr><th>Language</th><th class="num">N</th><th class="num">Median</th></tr></thead><tbody>$language_rows</tbody></table></article>
      <article class="card"><h3>Top role medians</h3><table><thead><tr><th>Role</th><th class="num">N</th><th class="num">Median</th></tr></thead><tbody>$role_rows</tbody></table></article>
    </div>
  </section>

  <footer>
    <span>Source: 2025 Stack Overflow Developer Survey; World Bank household-consumption PPP and official exchange rate.</span>
    <span>Median annual compensation before taxes. Descriptive analysis, not causal.</span>
  </footer>
</div>
</body>
</html>
"""
    ).substitute(
        salary_n=f"{salary_n:,}",
        nigeria_n=str(nigeria_n),
        ppp_year=str(ppp_year),
        global_median=money(global_median),
        nigeria_median=money(nigeria_median),
        nigeria_ppp=money(nigeria_ppp),
        ppp_multiplier=f"{ppp_multiplier:.2f}x",
        language_note=escape(
            f"{top_language['group']} has the highest median among languages with at least 100 responses, at {money(float(top_language['median_usd']))}. That ranking describes who uses each language, not a causal effect of learning it."
        ),
        role_note=escape(
            f"{top_role['group']} tops the role medians at {money(float(top_role['median_usd']))}. Role categories overlap, so the ranking is descriptive."
        ),
        entry_pay=money(float(experience.loc["0-2 years", "median_usd"])),
        senior_pay=money(float(experience.loc["16+ years", "median_usd"])),
        remote_gap=money(remote_gap),
        remote_n=f"{int(remote.loc['Remote', 'n']):,}",
        remote_pay=money(float(remote.loc["Remote", "median_usd"])),
        hybrid_n=f"{int(remote.loc['Hybrid', 'n']):,}",
        hybrid_pay=money(float(remote.loc["Hybrid", "median_usd"])),
        person_n=f"{int(remote.loc['In-person', 'n']):,}",
        person_pay=money(float(remote.loc["In-person", "median_usd"])),
        nigeria_note=escape(
            f"Nigeria's median is {money(nigeria_median)} nominal. Using the 2025 World Bank household-consumption PPP factor and official exchange rate, it is about {money(nigeria_ppp)} in international dollars. The nominal gap is large; the PPP gap is smaller but still substantial."
        ),
        nominal_ratio=f"{nominal_ratio:.1f}",
        ppp_ratio=f"{ppp_ratio:.1f}",
        language_rows=language_rows,
        role_rows=role_rows,
    )

    (DASHBOARD / "index.html").write_text(html, encoding="utf-8")
    (DOCS / "dashboard.html").write_text(html, encoding="utf-8")
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print("Wrote dashboard to dashboard/index.html, docs/dashboard.html and docs/index.html")


if __name__ == "__main__":
    main()
