import pandas as pd
import numpy as np
from src.ingest.db import get_connection

def build_features():
    conn = get_connection()
    incidents = pd.read_sql_query("SELECT * FROM incidents", conn)
    updates = pd.read_sql_query("SELECT * FROM incident_updates", conn)

    # 1. Converting temporal text strings into computable dates, with support for various ISO 8601 formats
    incidents["created_at"] = pd.to_datetime(incidents["created_at"], format="ISO8601", utc=True)
    incidents["resolved_at"] = pd.to_datetime(incidents["resolved_at"], format="ISO8601", utc=True)
    updates["created_at"] = pd.to_datetime(updates["created_at"], format="ISO8601", utc=True)

    # 2. Extracting the first time the cause was identified for each incident
    identified = (
        updates[updates["status"] == "identified"]
        .groupby("incident_id")["created_at"]
        .min()
        .reset_index()
        .rename(columns={"created_at": "identified_at"})
    )
    df = incidents.merge(identified, on="incident_id", how="left")

    # 3. Calculating durations in minutes (MTTR, MTTI, Remediation)
    df["mttr_minutes"] = (df["resolved_at"] - df["created_at"]).dt.total_seconds() / 60.0
    df["mtti_minutes"] = (df["identified_at"] - df["created_at"]).dt.total_seconds() / 60.0
    df["remediation_minutes"] = (df["resolved_at"] - df["identified_at"]).dt.total_seconds() / 60.0

    # Cleaning up any negative values ​​resulting from out-of-order updates
    df.loc[df["mtti_minutes"] < 0, "mtti_minutes"] = np.nan
    df.loc[df["remediation_minutes"] < 0, "remediation_minutes"] = np.nan
    df.loc[df["mttr_minutes"] < 0, "mttr_minutes"] = np.nan

    # 4. Extracting the day of the week and the time of occurrence
    df["day_of_week"] = df["created_at"].dt.day_name()
    df["hour_of_day"] = df["created_at"].dt.hour

    # 5. Detect outliers (IQR) for each company independently, while retaining the 'provider' column
    q1 = df.groupby("provider")["mttr_minutes"].transform(lambda s: s.quantile(0.25))
    q3 = df.groupby("provider")["mttr_minutes"].transform(lambda s: s.quantile(0.75))
    iqr = q3 - q1
    df["iqr_upper_bound"] = q3 + 1.5 * iqr
    df["is_outlier"] = df["mttr_minutes"] > df["iqr_upper_bound"]

    # 6. Saving the final table to SQLite and CSV
    df.to_sql("processed_incidents", conn, if_exists="replace", index=False)
    df.to_csv("data/processed_incidents.csv", index=False)
    conn.close()

    # Printing a summary comparison table
    summary = df.groupby("provider").agg(
        total_incidents=("incident_id", "count"),
        resolved_count=("mttr_minutes", "count"),
        median_mttr=("mttr_minutes", "median"),
        mean_mttr=("mttr_minutes", "mean"),
        outliers=("is_outlier", "sum")
    ).round(2)

    print("[DONE] Processed features saved to SQLite & CSV.\n")
    print(summary)

if __name__ == "__main__":
    build_features()
