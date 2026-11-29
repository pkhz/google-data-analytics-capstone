from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "dia_figures_clean.csv"
REVENUE_CHART_PATH = PROJECT_DIR / "sea_gaming_revenue_chart.png"
PLAYERS_CHART_PATH = PROJECT_DIR / "sea_gaming_players_chart.png"

SEA_MARKETS = [
    "Southeast Asia",
    "Malaysia",
    "Thailand",
    "Indonesia",
    "Vietnam",
    "Philippines",
    "Singapore",
]


def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["metric"] = df["metric"].fillna("").astype(str)
    df["subject"] = df["subject"].fillna("").astype(str)
    df["period"] = pd.to_numeric(df["period"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df


def prepare_visual_data(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    sea_df = df[df["subject"].isin(SEA_MARKETS)].copy()
    sea_df["is_forecast"] = sea_df["is_forecast"].fillna(False)
    sea_df = sea_df[~sea_df["is_forecast"]].copy()

    revenue = (
        sea_df[sea_df["metric"] == "games_revenue"]
        .dropna(subset=["value"])
        .loc[lambda x: x["period"].eq(2025)]
        .sort_values("value", ascending=True)
        .drop_duplicates(subset=["subject"], keep="last")
        .sort_values("value", ascending=True)
    )

    players = (
        sea_df[sea_df["metric"] == "gamers"]
        .dropna(subset=["value"])
        .loc[lambda x: x["period"].eq(2025)]
        .sort_values("value", ascending=True)
        .drop_duplicates(subset=["subject"], keep="last")
        .sort_values("value", ascending=True)
    )

    return revenue, players


def save_chart(df: pd.DataFrame, title: str, ylabel: str, color: str, output_path: str):
    plt.figure(figsize=(10, 6))
    plt.bar(df["subject"], df["value"] / 1_000_000, color=color)
    plt.title(title)
    plt.ylabel(ylabel)
    plt.xlabel("Market")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def main():
    df = load_data(CSV_PATH)
    revenue_plot, players_plot = prepare_visual_data(df)

    save_chart(
        revenue_plot,
        "Gaming Market Revenue by SEA Market (USD millions)",
        "Revenue (USD millions)",
        "steelblue",
        REVENUE_CHART_PATH,
    )

    save_chart(
        players_plot,
        "Estimated Gamers by SEA Market (millions)",
        "Gamers (millions)",
        "darkgreen",
        PLAYERS_CHART_PATH,
    )

    print("Revenue chart saved:", REVENUE_CHART_PATH)
    print(revenue_plot[["subject", "value"]].to_string(index=False))
    print("\nPlayers chart saved:", PLAYERS_CHART_PATH)
    print(players_plot[["subject", "value"]].to_string(index=False))


if __name__ == "__main__":
    main()
