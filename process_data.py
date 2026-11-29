from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "dia-figures.csv"
OUTPUT_PATH = PROJECT_DIR / "dia_figures_clean.csv"


def load_dataset(path: str | Path) -> pd.DataFrame:
    """Load the DIA CSV while skipping the source comment line and using the actual header row."""
    df = pd.read_csv(path, comment="#", header=1)
    return df


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    # 1. Standardize column names
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]

    # 2. Remove obvious whitespace issues
    for col in [c for c in df.columns if c not in ["value", "value_max", "source_date"]]:
        if df[col].dtype == "object":
            df[col] = df[col].astype(str).str.strip()

    # 3. Replace blank strings with missing values
    df = df.replace(r"^\s*$", np.nan, regex=True)

    # 4. Handle missing values
    df["forecast"] = df["forecast"].fillna("no")
    df["value_text"] = df["value_text"].fillna(df["value"])

    # 5. Convert numeric columns
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["value_max"] = pd.to_numeric(df["value_max"], errors="coerce")

    # 6. Convert dates where possible
    df["source_date"] = pd.to_datetime(df["source_date"], errors="coerce")

    # 7. Remove or investigate duplicates
    # Use a business key based on metric + subject + period + source_url + value
    key_cols = ["metric", "subject", "period", "source_url", "value"]
    df["duplicate_flag"] = df.duplicated(subset=key_cols, keep=False)
    df = df.drop_duplicates(subset=key_cols, keep="first").copy()

    # 8. Standardize formats
    df["metric"] = df["metric"].fillna("unknown").str.strip()
    df["metric_label"] = df["metric_label"].fillna("unknown").str.strip()
    df["subject"] = df["subject"].fillna("unknown").str.strip()
    df["subject2"] = df["subject2"].fillna("unknown").str.strip()
    df["currency"] = df["currency"].fillna("unknown").str.strip()
    df["unit"] = df["unit"].fillna("unknown").str.strip()

    # 9. Check invalid or impossible values
    # If value_max exists and is lower than value, mark as suspicious
    df["invalid_range_flag"] = np.where(
        df["value_max"].notna() & df["value"].notna() & (df["value_max"] < df["value"]),
        True,
        False,
    )

    # 10. Create calculated columns
    df["has_range"] = df["value_max"].notna().astype(int)
    df["value_gap"] = np.where(
        df["value_max"].notna() & df["value"].notna(),
        df["value_max"] - df["value"],
        np.nan,
    )
    df["is_forecast"] = df["forecast"].str.lower().eq("yes").fillna(False)
    df["source_present"] = df["source_url"].notna().astype(int)

    # 11. Keep a clean copy for analysis
    df = df.sort_values(["subject", "metric", "period"]).reset_index(drop=True)
    return df


def main():
    df = load_dataset(CSV_PATH)
    cleaned = clean_dataset(df)

    print("Original rows:", len(df))
    print("Cleaned rows:", len(cleaned))
    print("Duplicate rows removed:", len(df) - len(cleaned))
    print("Missing value count in value column:", cleaned["value"].isna().sum())
    print("Invalid range rows:", cleaned["invalid_range_flag"].sum())

    cleaned.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved cleaned data to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
