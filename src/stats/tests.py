from itertools import combinations
import pandas as pd
from scipy import stats
from src.ingest.db import get_connection

def run_statistical_tests():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM processed_incidents", conn)
    conn.close()

    # استبعاد الحوادث التي لم تُحل بعد (إن وجدت)
    df = df.dropna(subset=["mttr_minutes"])
    providers = sorted(df["provider"].unique())

    lines = []
    lines.append("=== 1. SHAPIRO-WILK NORMALITY TEST (MTTR) ===")
    for p in providers:
        values = df[df["provider"] == p]["mttr_minutes"]
        stat, p_val = stats.shapiro(values)
        dist_type = "Non-Normal (Skewed)" if p_val < 0.05 else "Normal"
        lines.append(f"{p:12s} | W = {stat:.4f} | p = {p_val:.4e} -> {dist_type}")

    lines.append("\n=== 2. KRUSKAL-WALLIS H-TEST (ALL PROVIDERS) ===")
    groups = [df[df["provider"] == p]["mttr_minutes"].values for p in providers]
    h_stat, kw_p = stats.kruskal(*groups)
    kw_sig = "Significant Difference (p < 0.05)" if kw_p < 0.05 else "No Significant Difference"
    lines.append(f"H-statistic = {h_stat:.4f} | p-value = {kw_p:.4e} -> {kw_sig}")

    lines.append("\n=== 3. PAIRWISE MANN-WHITNEY U TESTS ===")
    for p1, p2 in combinations(providers, 2):
        g1 = df[df["provider"] == p1]["mttr_minutes"]
        g2 = df[df["provider"] == p2]["mttr_minutes"]
        u_stat, u_p = stats.mannwhitneyu(g1, g2, alternative="two-sided")
        sig = "SIGNIFICANT" if u_p < 0.05 else "Not significant"
        lines.append(f"{p1:10s} vs {p2:10s} | U = {u_stat:6.1f} | p = {u_p:.4f} ({sig})")

    report = "\n".join(lines)
    with open("data/statistical_report.txt", "w", encoding="utf-8") as f:
        f.write(report)

    print(report)
    print("\n[DONE] Saved full report to data/statistical_report.txt")

if __name__ == "__main__":
    run_statistical_tests()
