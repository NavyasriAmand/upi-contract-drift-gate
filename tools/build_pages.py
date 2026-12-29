"""Build dual-published Aquamarine Haze editorial GitHub Pages at / and docs/."""

from __future__ import annotations

import json
from pathlib import Path


def render_css(bg_url: str) -> str:
    return (
        ":root {\n"
        "  --ink: #18424D;\n"
        "  --muted: #2E5D68;\n"
        "  --accent: #6FAEBA;\n"
        "  --mist: #BFD8DB;\n"
        "  --ice: #E8F7FA;\n"
        "  --paper: #F3EEE5;\n"
        "}\n"
        "* { box-sizing: border-box; }\n"
        "body {\n"
        "  margin: 0;\n"
        '  font-family: "Inter", system-ui, -apple-system, sans-serif;\n'
        "  color: var(--ink);\n"
        "  background-color: var(--paper);\n"
        "  background-image:\n"
        "    linear-gradient(rgba(243, 238, 229, 0.76), rgba(232, 247, 250, 0.86)),\n"
        f'    url("{bg_url}");\n'
        "  background-size: cover;\n"
        "  background-attachment: fixed;\n"
        "  background-position: center;\n"
        "  line-height: 1.65;\n"
        "}\n"
        "main { max-width: 1020px; margin: 0 auto; padding: 48px 24px 72px; }\n"
        "header.hero {\n"
        "  background: rgba(255, 255, 255, 0.88);\n"
        "  border: 1px solid rgba(111, 174, 186, 0.35);\n"
        "  border-left: 6px solid var(--ink);\n"
        "  border-radius: 16px; padding: 36px 40px;\n"
        "  backdrop-filter: blur(8px); margin-bottom: 32px;\n"
        "}\n"
        ".eyebrow {\n"
        "  text-transform: uppercase; letter-spacing: 0.12em;\n"
        "  font-size: 0.78rem; font-weight: 700; color: var(--muted); margin: 0 0 8px;\n"
        "}\n"
        "h1 { font-family: Georgia, serif; font-size: 2.35rem; margin: 0 0 12px; }\n"
        ".lead { font-size: 1.08rem; color: var(--muted); margin: 0 0 20px; }\n"
        ".cta-row { display: flex; gap: 12px; flex-wrap: wrap; }\n"
        ".btn {\n"
        "  display: inline-block; padding: 10px 18px; border-radius: 8px;\n"
        "  text-decoration: none; font-weight: 600; font-size: 0.92rem;\n"
        "}\n"
        ".btn-primary { background: var(--ink); color: #FFFFFF; }\n"
        ".btn-secondary { background: var(--mist); color: var(--ink); }\n"
        ".grid {\n"
        "  display: grid; gap: 16px; margin-bottom: 32px;\n"
        "  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));\n"
        "}\n"
        ".card {\n"
        "  background: rgba(255, 255, 255, 0.90);\n"
        "  border: 1px solid rgba(111, 174, 186, 0.45);\n"
        "  border-radius: 12px; padding: 20px;\n"
        "}\n"
        ".metric-label {\n"
        "  font-size: 0.82rem; text-transform: uppercase;\n"
        "  letter-spacing: 0.06em; color: var(--muted);\n"
        "}\n"
        ".metric-value {\n"
        "  font-family: Georgia, serif; font-size: 1.85rem;\n"
        "  font-weight: 700; color: var(--ink); margin: 4px 0;\n"
        "}\n"
        "section.panel {\n"
        "  background: rgba(255, 255, 255, 0.90);\n"
        "  border: 1px solid rgba(111, 174, 186, 0.25);\n"
        "  border-radius: 14px; padding: 28px 32px; margin-bottom: 28px;\n"
        "}\n"
        "h2 { font-family: Georgia, serif; font-size: 1.45rem; margin-top: 0; }\n"
        "img.evidence {\n"
        "  width: 100%; border-radius: 10px;\n"
        "  border: 1px solid rgba(111, 174, 186, 0.30);\n"
        "}\n"
        "pre {\n"
        "  background: #13333C; color: #E8F7FA; padding: 16px 20px;\n"
        "  border-radius: 10px; overflow-x: auto; font-size: 0.88rem;\n"
        "}\n"
        "footer { text-align: center; color: var(--muted); font-size: 0.86rem; }\n"
    )


def render_html(metrics: dict[str, object], asset_prefix: str, css_href: str) -> str:
    repo_url = "https://github.com/NavyasriAmand/upi-contract-drift-gate"
    metrics_url = f"{repo_url}/blob/main/docs/metrics.json"
    risk = metrics["traffic_at_risk_pct"]
    safe_risk = metrics["expand_contract_traffic_at_risk_pct"]
    brk = metrics["breaking_changes_count"]
    warns = metrics["warning_changes_count"]
    esc = metrics["ungated_escape_rate_pct"]
    cov = metrics["coverage_line_pct"]
    tests = metrics["tests_total"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>upi-contract-drift-gate | UPI API Release Gate</title>
  <link rel="stylesheet" href="{css_href}" />
</head>
<body>
  <main>
    <header class="hero">
      <p class="eyebrow">Payment Platform Release Governance</p>
      <h1>upi-contract-drift-gate</h1>
      <p class="lead">
        Deterministic REST API schema drift gate and traffic-weighted mobile client
        blast-radius analyzer for multi-platform UPI payment releases.
      </p>
      <div class="cta-row">
        <a class="btn btn-primary" href="{repo_url}">View Repository</a>
        <a class="btn btn-secondary" href="{metrics_url}">Verified Receipts JSON</a>
      </div>
    </header>
    <div class="grid">
      <div class="card">
        <div class="metric-label">Active Traffic at Risk</div>
        <div class="metric-value">{risk}% -&gt; {safe_risk}%</div>
        <div>Via expand-and-contract migration</div>
      </div>
      <div class="card">
        <div class="metric-label">Breaking Drift Caught</div>
        <div class="metric-value">{brk} breaking</div>
        <div>Plus {warns} SLA timeout warning</div>
      </div>
      <div class="card">
        <div class="metric-label">12-Release Escape Rate</div>
        <div class="metric-value">{esc}% -&gt; 0.0%</div>
        <div>Zero breaking escapes under CI gate</div>
      </div>
      <div class="card">
        <div class="metric-label">Verified Coverage</div>
        <div class="metric-value">{cov:.2f}%</div>
        <div>{tests} property-named tests</div>
      </div>
    </div>
    <section class="panel">
      <h2>Verified Release Evidence</h2>
      <img class="evidence" src="{asset_prefix}evidence/upi_drift_overview.png"
           alt="UPI Contract Drift Evidence Chart" />
    </section>
    <section class="panel">
      <h2>Architecture Pipeline</h2>
      <img class="evidence" src="{asset_prefix}architecture.svg"
           alt="UPI Contract Drift Gate Architecture" />
    </section>
    <section class="panel">
      <h2>Reproduce Locally</h2>
      <pre>make verify
PYTHONPATH=src python3 -m upi_contract_drift_gate.cli --json --allow-faults</pre>
    </section>
    <footer>Built by Navyasri Amand &middot; Zero-dependency Python 3.11-3.13</footer>
  </main>
</body>
</html>
"""


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    metrics = json.loads((repo / "docs/metrics.json").read_text(encoding="utf-8"))
    (repo / "styles.css").write_text(
        render_css("docs/bg-aquamarine-haze.jpg"), encoding="utf-8"
    )
    (repo / "index.html").write_text(
        render_html(metrics, "docs/", "styles.css"), encoding="utf-8"
    )
    (repo / "docs/styles.css").write_text(
        render_css("bg-aquamarine-haze.jpg"), encoding="utf-8"
    )
    (repo / "docs/index.html").write_text(
        render_html(metrics, "", "styles.css"), encoding="utf-8"
    )
    print("Built dual-published Aquamarine Haze GitHub Pages at / and docs/.")


if __name__ == "__main__":
    main()
