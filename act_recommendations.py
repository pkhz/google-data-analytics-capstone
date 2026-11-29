from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "dia_figures_clean.csv"


def load_clean_data(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["period"] = pd.to_numeric(df["period"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["is_forecast"] = df["is_forecast"].fillna(False)
    return df


def get_2025_value(df: pd.DataFrame, subject: str, metric: str) -> float:
    rows = df[
        df["subject"].eq(subject)
        & df["metric"].eq(metric)
        & df["period"].eq(2025)
        & ~df["is_forecast"]
        & df["value"].notna()
    ]
    if rows.empty:
        raise ValueError(f"No 2025 non-forecast value found for {subject} / {metric}")
    return float(rows["value"].max())


def build_recommendations(df: pd.DataFrame) -> list[str]:
    sea_revenue = get_2025_value(df, "Southeast Asia", "games_revenue")
    sea_gamers = get_2025_value(df, "Southeast Asia", "gamers")
    malaysia_revenue = get_2025_value(df, "Malaysia", "games_revenue")
    malaysia_gamers = get_2025_value(df, "Malaysia", "gamers")
    malaysia_share = malaysia_revenue / sea_revenue

    malaysia_penetration = df[
        df["subject"].eq("Malaysia")
        & df["metric"].eq("gamer_penetration")
        & ~df["is_forecast"]
        & df["value"].notna()
    ]
    penetration_text = ""
    if not malaysia_penetration.empty:
        penetration = malaysia_penetration.sort_values("value", ascending=False)["value"].iloc[0]
        penetration_text = f" with a reported gamer penetration of about {penetration:.0f}%"

    return [
        (
            "Use a regional SEA launch plan with localized country priorities rather than "
            f"treating the market as a niche. The dataset indicates about {sea_gamers / 1_000_000:.0f} "
            f"million gamers and ${sea_revenue / 1_000_000_000:.1f} billion in 2025 gaming revenue."
        ),
        (
            "Run Malaysia as a controlled market-entry pilot before broader expansion. Malaysia "
            f"has about {malaysia_gamers / 1_000_000:.1f} million gamers, approximately "
            f"${malaysia_revenue / 1_000_000_000:.2f} billion in 2025 gaming revenue, and "
            f"represents about {malaysia_share:.1%} of the reported regional revenue{penetration_text}."
        ),
        (
            "For the pilot, localize game content, language, pricing, and payment options; then "
            "track downloads, activation, retention, average revenue per user, and acquisition cost "
            "by channel and market. Expand only when unit economics and engagement meet defined targets."
        ),
    ]


def main() -> None:
    df = load_clean_data(CSV_PATH)
    recommendations = build_recommendations(df)

    print("RECOMMENDATIONS")
    for number, recommendation in enumerate(recommendations, start=1):
        print(f"{number}. {recommendation}")

    print("\nSTAKEHOLDER USE")
    print("Product: select pilot features and localization needs.")
    print("Marketing: prioritize countries and channels for market tests.")
    print("Finance: set investment gates using revenue, conversion, and acquisition-cost targets.")
    print("Leadership: use the report as a market-screening input, not a final investment forecast.")

    print("\nEXPECTED IMPACT")
    print("A staged launch may reduce market-entry risk, improve localization, and direct investment toward markets with demonstrated demand.")

    print("\nLIMITATIONS")
    print("This aggregated dataset does not establish profitability, acquisition cost, retention, customer behavior, competitive intensity, or causal relationships.")

    print("\nFURTHER ANALYSIS")
    print("Validate the market-entry decision with primary research, campaign tests, competitor pricing, platform revenue shares, and country-level retention and payment data.")


if __name__ == "__main__":
    main()
