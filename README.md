# Cloud & SaaS Outage Reliability Analyzer

Author: Ahmad Nidal Al-Nidami (https://github.com/ar-osu)

An end-to-end Site Reliability Engineering (SRE) telemetry and statistical benchmarking pipeline that ingests real-world incident logs from five major cloud and SaaS platforms (GitHub, Cloudflare, Discord, OpenAI, and Vercel), computes recovery metrics (MTTR, MTTI, and Remediation Time), isolates extreme anomalies via IQR filtering, validates reliability differences using non-parametric hypothesis testing, and compiles a standalone interactive HTML report.

---

## Key Statistical Findings

Across 225 real incidents ingested from public Statuspage APIs:

* Non-Normal Distribution: Shapiro-Wilk normality tests (p < 0.05 across all providers) confirm that incident recovery durations are heavily right-skewed, requiring non-parametric statistical methods rather than parametric means.
* Cross-Provider Variance: The Kruskal-Wallis H-test (H = 9.7897, p = 0.0441) demonstrates statistically significant differences in recovery speed across the five platforms.
* Benchmarking Leaders & Bottlenecks:
  * Cloudflare achieves the fastest baseline recovery (Median MTTR: 39.82 min).
  * OpenAI exhibits statistically slower resolution times (Median MTTR: 84.07 min, pairwise Mann-Whitney U p < 0.05 against all four competitors).
  * Outlier Distortion: Rare catastrophic incidents inflate arithmetic averages dramatically (e.g., OpenAI's mean MTTR jumps from 84.07 min median to 640.68 min due to 2 IQR outliers).

---

## Project Architecture

    Cloud-Outage-Analyzer/
    ├── app/
    │   └── generate_report.py      # Builds standalone interactive Plotly HTML report
    ├── data/
    │   ├── outages.db              # Normalized SQLite database (auto-generated)
    │   ├── processed_incidents.csv # Cleaned dataset with SRE metrics (auto-generated)
    │   └── statistical_report.txt  # Hypothesis test results (auto-generated)
    ├── src/
    │   ├── ingest/
    │   │   ├── db.py               # Relational SQLite schema (incidents, updates, components)
    │   │   └── fetcher.py          # Idempotent Statuspage JSON API ingestion pipeline
    │   ├── processing/
    │   │   └── features.py         # MTTR/MTTI calculation, temporal extraction & IQR outlier flagging
    │   └── stats/
    │       └── tests.py            # Shapiro-Wilk, Kruskal-Wallis & Mann-Whitney U tests
    ├── main.py                     # Single-command full pipeline orchestrator
    ├── report.html                 # Generated interactive web report (auto-generated)
    └── requirements.txt            # Python dependencies

---

## Tech Stack

* Data Ingestion & Storage: Python, requests, SQLite3 (normalized 3-table schema with foreign-key constraints)
* Feature Engineering: pandas, numpy
* Statistical Inference: scipy.stats (Shapiro-Wilk, Kruskal-Wallis H, Mann-Whitney U)
* Interactive Reporting: plotly (standalone self-contained HTML output)

---

## Quick Start

### 1. Clone & Set Up Virtual Environment

    git clone https://github.com/ar-osu/Cloud-Outage-Analyzer.git
    cd Cloud-Outage-Analyzer

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt

### 2. Run the Full Pipeline (One Command)

Execute main.py to fetch fresh incident data, build the SQLite database, compute SRE metrics, run statistical tests, and open report.html in your default browser:

    python main.py

To run the pipeline headlessly without launching a browser window:

    python main.py --no-browser

---

## Methodology Overview

1. Idempotent Ingestion (src/ingest/): Fetches incident histories from Statuspage v2 APIs and normalizes them into incidents, incident_updates, and incident_components tables using INSERT OR REPLACE / INSERT OR IGNORE to prevent duplicate records across repeated runs.
2. SRE Feature Engineering (src/processing/features.py):
   * MTTR (Mean/Median Time to Resolve): resolved_at - created_at
   * MTTI (Time to Identify): identified_at - created_at
   * Remediation Time: resolved_at - identified_at
   * Outlier Detection: Flags incidents exceeding Q3 + 1.5 * IQR per provider.
3. Hypothesis Testing (src/stats/tests.py): Evaluates distribution normality and pairwise provider differences at significance level alpha = 0.05.
4. Visualization (app/generate_report.py): Exports a zero-dependency interactive report.html featuring summary scorecards, baseline MTTR box plots, diagnosis-vs-remediation breakdowns, vulnerable subsystem rankings, and full statistical test logs.

---

## Author

Ahmad Nidal Al-Nidami
GitHub: @ar-osu (https://github.com/ar-osu)
