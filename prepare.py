from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "dia-figures.csv"

# Load the dataset
df = pd.read_csv(CSV_PATH)

# Preview the data
print(df.head())

# Check dataset shape
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

# View column names
print(df.columns.tolist())

# Filter for Southeast Asia gaming-related rows
gaming_rows = df[
    df["subject"].str.contains("Southeast Asia|Malaysia|Thailand|Indonesia|Vietnam|Philippines|Singapore", case=False, na=False)
    & df["metric"].str.contains("game|gaming|gamer|esports|mobile_games", case=False, na=False)
]

print(gaming_rows[["metric", "metric_label", "subject", "period", "value", "currency", "source_title"]].head(20))