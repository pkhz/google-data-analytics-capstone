import re
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "dia_figures_clean.csv"
SEA_MARKETS = [
    "Southeast Asia",
    "Malaysia",
    "Thailand",
    "Indonesia",
    "Vietnam",
    "Philippines",
    "Singapore",
    "Cambodia",
    "Myanmar",
]


def load_clean_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["metric"] = df["metric"].fillna("").astype(str)
    df["metric_label"] = df["metric_label"].fillna("").astype(str)
    df["subject"] = df["subject"].fillna("").astype(str)
    return df


def filter_gaming_rows(df: pd.DataFrame) -> pd.DataFrame:
    pattern = re.compile(r"game|gaming|gamer|esports|mobile_games", re.I)
    mask = df["subject"].str.contains("|".join(SEA_MARKETS), case=False, na=False) & (
        df["metric"].str.contains(pattern, na=False) |
        df["metric_label"].str.contains(pattern, na=False)
    )
    return df.loc[mask].copy()


def summarize_markets(df: pd.DataFrame) -> pd.DataFrame:
    gaming = df.copy()
    gaming["value"] = pd.to_numeric(gaming["value"], errors="coerce")

    summary = []
    for market in SEA_MARKETS:
        group = gaming[gaming["subject"].str.contains(market, case=False, na=False)]
        if group.empty:
            continue

        revenue = group[group["metric"].eq("games_revenue")]
        gamers = group[group["metric"].eq("gamers")]
        penetration = group[group["metric"].eq("gamer_penetration")]

        latest_revenue = revenue.sort_values("period", na_position="last").head(1)
        latest_gamers = gamers.sort_values("period", na_position="last").head(1)
        latest_pen = penetration.sort_values("period", na_position="last").head(1)

        summary.append({
            "market": market,
            "latest_revenue_usd": float(latest_revenue["value"].max()) if not latest_revenue.empty else None,
            "latest_gamers": float(latest_gamers["value"].max()) if not latest_gamers.empty else None,
            "latest_penetration_pct": float(latest_pen["value"].max()) if not latest_pen.empty else None,
        })

    return pd.DataFrame(summary)


def print_findings(df: pd.DataFrame):
    gaming = filter_gaming_rows(df)
    summary = summarize_markets(gaming)

    print("=== Gaming market summary (SEA relevant rows) ===")
    print(summary.sort_values(["latest_revenue_usd", "latest_gamers"], ascending=False).to_string(index=False))

    sea_total_gamers = gaming.loc[gaming["subject"].eq("Cambodia + Indonesia + Malaysia + Myanmar + Philippines + Singapore"), "value"]
    if not sea_total_gamers.empty:
        print("\nSEA total gamers estimate:", sea_total_gamers.iloc[0])

    malaysia = gaming[gaming["subject"].eq("Malaysia")]
    malaysia_revenue = malaysia[malaysia["metric"].eq("games_revenue")]
    malaysia_gamers = malaysia[malaysia["metric"].eq("gamers")]
    malaysia_pen = malaysia[malaysia["metric"].eq("gamer_penetration")]

    print("\nMalaysia revenue rows:")
    print(malaysia_revenue[["period", "value", "value_text"]].drop_duplicates().to_string(index=False))
    print("\nMalaysia gamer rows:")
    print(malaysia_gamers[["period", "value", "value_text"]].drop_duplicates().to_string(index=False))
    print("\nMalaysia penetration rows:")
    print(malaysia_pen[["period", "value", "value_text"]].drop_duplicates().to_string(index=False))

    sea_growth = gaming[gaming["metric"].eq("games_revenue_growth")]
    if not sea_growth.empty:
        print("\nSEA growth rows:")
        print(sea_growth[["subject", "period", "value", "value_text"]].drop_duplicates().to_string(index=False))


if __name__ == "__main__":
    df = load_clean_data(CSV_PATH)
    print_findings(df)
