import sys
import webbrowser
from pathlib import Path

from src.ingest.fetcher import fetch_and_store
from src.processing.features import build_features
from src.stats.tests import run_statistical_tests
from app.generate_report import generate_html_report

def run_full_pipeline(open_browser: bool = True):
    print("=" * 55)
    print("  CLOUD & SAAS OUTAGE ANALYZER - FULL PIPELINE")
    print("=" * 55)

    print("\n[STEP 1/4] Fetching real-time incident data & building SQLite DB...")
    fetch_and_store()

    print("\n[STEP 2/4] Engineering SRE metrics (MTTR, MTTI) & IQR outliers...")
    build_features()

    print("\n[STEP 3/4] Running non-parametric statistical inference tests...")
    run_statistical_tests()

    print("\n[STEP 4/4] Generating standalone interactive HTML report...")
    generate_html_report()

    report_path = Path("report.html").resolve()
    print("\n" + "=" * 55)
    print(f"[SUCCESS] Pipeline complete! Report ready at:\n{report_path}")
    print("=" * 55)

    if open_browser and report_path.exists():
        webbrowser.open(report_path.as_uri())

if __name__ == "__main__":
    no_open = "--no-browser" in sys.argv
    run_full_pipeline(open_browser=not no_open)
