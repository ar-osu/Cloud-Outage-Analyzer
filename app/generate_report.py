import sqlite3
from pathlib import Path
import pandas as pd
import plotly.express as px
from scipy import stats

DB_PATH = Path("data/outages.db")
REPORT_TXT_PATH = Path("data/statistical_report.txt")
OUTPUT_HTML = Path("report.html")

def generate_html_report():
    if not DB_PATH.exists():
        print("[ERROR] Database not found. Run fetcher and features scripts first.")
        return

    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM processed_incidents", conn)
    comps = pd.read_sql_query("SELECT * FROM incident_components", conn)
    conn.close()

    df["is_outlier"] = df["is_outlier"].astype(bool)
    clean_df = df[~df["is_outlier"]].copy()

    # 1. Summary Table
    summary = (
        df.groupby("provider")
        .agg(
            Total_Incidents=("incident_id", "count"),
            Median_MTTR_min=("mttr_minutes", "median"),
            Mean_MTTR_min=("mttr_minutes", "mean"),
            Median_MTTI_min=("mtti_minutes", "median"),
            IQR_Outliers=("is_outlier", "sum"),
        )
        .round(2)
        .reset_index()
    )
    summary_table_html = summary.to_html(index=False, classes="styled-table")

    # 2. Chart 1: MTTR Box Plot (Baseline without extreme outliers)
    fig_box = px.box(
        clean_df.dropna(subset=["mttr_minutes"]),
        x="provider",
        y="mttr_minutes",
        color="provider",
        points="all",
        title="Recovery Time Distribution (MTTR - Baseline Without Extreme Outliers)",
        labels={"provider": "Provider", "mttr_minutes": "Minutes"},
    )
    fig_box.update_layout(showlegend=False, template="plotly_white", height=420)
    chart_box_html = fig_box.to_html(full_html=False, include_plotlyjs="cdn")

    # 3. Chart 2: Diagnosis vs Remediation
    stage_df = (
        clean_df.groupby("provider")[["mtti_minutes", "remediation_minutes"]]
        .median()
        .reset_index()
        .melt(id_vars="provider", var_name="Stage", value_name="Median Minutes")
    )
    stage_df["Stage"] = stage_df["Stage"].replace({
        "mtti_minutes": "Diagnosis (MTTI)",
        "remediation_minutes": "Remediation (Fix)",
    })
    fig_stage = px.bar(
        stage_df,
        x="provider",
        y="Median Minutes",
        color="Stage",
        barmode="group",
        title="Median Diagnosis (MTTI) vs. Remediation Time",
        labels={"provider": "Provider"},
    )
    fig_stage.update_layout(template="plotly_white", height=420)
    chart_stage_html = fig_stage.to_html(full_html=False, include_plotlyjs=False)

    # 4. Chart 3: Top Affected Subsystems
    merged_comps = comps.merge(df[["incident_id", "provider"]], on="incident_id", how="inner")
    top_comps = (
        merged_comps.groupby(["provider", "component_name"])
        .size()
        .reset_index(name="Incidents")
        .sort_values("Incidents", ascending=False)
        .head(10)
    )
    fig_comp = px.bar(
        top_comps,
        x="Incidents",
        y="component_name",
        color="provider",
        orientation="h",
        title="Top 10 Most Frequently Affected Subsystems",
        labels={"component_name": "Subsystem", "provider": "Provider"},
    )
    fig_comp.update_layout(yaxis={"categoryorder": "total ascending"}, template="plotly_white", height=420)
    chart_comp_html = fig_comp.to_html(full_html=False, include_plotlyjs=False)

    # 5. Statistical Report Text
    stat_text = REPORT_TXT_PATH.read_text(encoding="utf-8") if REPORT_TXT_PATH.exists() else "Statistical report not found."

    # Key conclusion, computed from the data
    groups = {p: g["mttr_minutes"].dropna() for p, g in df.groupby("provider")}
    medians = pd.Series({p: v.median() for p, v in groups.items()})

    def describe(provider):
        others = [o for o in groups if o != provider]
        sig = [o for o in others
               if stats.mannwhitneyu(groups[provider], groups[o]).pvalue < 0.05]
        names = ", ".join(sig) if sig else "none"
        return (f"<b>{provider}</b> (median MTTR <b>{medians[provider]:.1f} min</b>), "
                f"significantly different from {len(sig)} of {len(others)} providers: {names}")

    conclusion = (f"Fastest: {describe(medians.idxmin())}.<br>"
                  f"Slowest: {describe(medians.idxmax())}.")

    # 6. Assemble Standalone Webpage
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cloud & SaaS Outage Reliability Report</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f8fafc; color: #1e293b; margin: 0; padding: 0; line-height: 1.6; }}
        .container {{ max-width: 1100px; margin: 40px auto; padding: 0 20px; }}
        header {{ background: #0f172a; color: #ffffff; padding: 32px; border-radius: 12px; margin-bottom: 24px; }}
        header h1 {{ margin: 0 0 8px 0; font-size: 28px; }}
        header p {{ margin: 0; color: #94a3b8; font-size: 15px; }}
        .card {{ background: #ffffff; border-radius: 12px; padding: 24px; margin-bottom: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); border: 1px solid #e2e8f0; }}
        .card h2 {{ margin-top: 0; font-size: 20px; color: #0f172a; border-bottom: 2px solid #f1f5f9; padding-bottom: 10px; }}
        .highlight {{ background: #eff6ff; border-left: 4px solid #2563eb; padding: 14px 18px; border-radius: 6px; margin-bottom: 16px; }}
        .styled-table {{ width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 15px; text-align: left; }}
        .styled-table th, .styled-table td {{ padding: 12px 15px; border-bottom: 1px solid #e2e8f0; }}
        .styled-table th {{ background-color: #f1f5f9; color: #334155; font-weight: 600; }}
        .styled-table tr:hover {{ background-color: #f8fafc; }}
        pre {{ background: #0f172a; color: #e2e8f0; padding: 18px; border-radius: 8px; overflow-x: auto; font-size: 13.5px; }}
        footer {{ text-align: center; color: #64748b; font-size: 13px; margin: 30px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Cloud & SaaS Outage Reliability Analyzer</h1>
            <p>End-to-End SRE Telemetry & Non-Parametric Statistical Benchmarking (225 Real Incidents)</p>
        </header>

        <div class="card">
            <h2>1. Executive Findings</h2>
            <div class="highlight">
                <strong>Key Conclusion:</strong><br>{conclusion}
            </div>
            {summary_table_html}
        </div>

        <div class="card">
            <h2>2. Recovery Speed Comparison (MTTR)</h2>
            {chart_box_html}
        </div>

        <div class="card">
            <h2>3. Diagnosis (MTTI) vs. Remediation Time</h2>
            {chart_stage_html}
        </div>

        <div class="card">
            <h2>4. Most Vulnerable Subsystems</h2>
            {chart_comp_html}
        </div>

        <div class="card">
            <h2>5. Non-Parametric Statistical Inference Results</h2>
            <pre>{stat_text}</pre>
        </div>

        <footer>Generated automatically by Cloud-Outage-Analyzer Pipeline</footer>
    </div>
</body>
</html>
"""
    OUTPUT_HTML.write_text(html_content, encoding="utf-8")
    print(f"[DONE] Standalone interactive website report saved to: {OUTPUT_HTML.resolve()}")

if __name__ == "__main__":
    generate_html_report()
