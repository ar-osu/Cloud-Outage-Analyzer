# Cloud & SaaS Outage Reliability Analyzer

Author: Ahmad Nidal Al-Nidami (https://github.com/ar-osu)

An end-to-end Site Reliability Engineering (SRE) telemetry and statistical benchmarking pipeline that ingests real-world incident logs from five major cloud and SaaS platforms (GitHub, Cloudflare, Discord, OpenAI, and Vercel), computes recovery metrics (MTTR, MTTI, and Remediation Time), isolates extreme anomalies via IQR filtering, validates reliability differences using non-parametric hypothesis testing, and compiles a standalone interactive HTML report.

---

## Key Statistical Findings

Across 225 real incidents ingested from public Statuspage APIs (13 with negative durations are excluded from MTTR):

* **Non-Normal Distribution:** Shapiro-Wilk tests (p < 0.05 for all providers) show that recovery durations are not normally distributed, so non-parametric methods are used.
* **Cross-Provider Variance:** The Kruskal-Wallis H-test (H = 11.37, p = 0.0227) shows a statistically significant difference across the five platforms.
* **Slowest:** OpenAI (median MTTR 100.33 min), slower than all four others (pairwise Mann-Whitney U p < 0.05, uncorrected).
* **Fastest median:** Cloudflare (48.61 min), though it is not significantly different from Discord, GitHub or Vercel.
* **Outlier Distortion:** A few very long incidents inflate averages (OpenAI's mean is 671.67 min against a median of 100.33 min).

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
