# SEA Market Opportunity Analysis

## Project Files and Folder Structure

```text
google-data-analytics-capstone/
├── .venv/                          # Local Python environment and installed packages
├── README.md                       # Full case study: Ask through Act
├── dia-figures.csv                 # Raw Digital in Asia dataset used in Step 2
├── prepare.py                      # Step 2: inspect and prepare the source dataset
├── process_data.py                 # Step 3: clean and transform the raw data
├── dia_figures_clean.csv           # Step 3 output used by later analysis
├── analyze_data.py                 # Step 4: filter, summarize, and analyze SEA gaming data
├── share_data.py                   # Step 5: generate presentation visualizations
├── sea_gaming_revenue_chart.png    # Step 5: Figure 1 revenue visualization
├── sea_gaming_players_chart.png    # Step 5: Figure 2 gamer-count visualization
└── act_recommendations.py          # Step 6: generate evidence-based recommendations
```

### File Use by Case-Study Step

| Step | Files | Purpose |
|---|---|---|
| 1. Ask | [README.md](README.md) | Defines the business problem, objectives, and analysis questions. |
| 2. Prepare | [dia-figures.csv](dia-figures.csv), [prepare.py](prepare.py) | Stores and inspects the original Digital in Asia dataset. |
| 3. Process | [process_data.py](process_data.py), [dia_figures_clean.csv](dia_figures_clean.csv) | Cleans the source data and produces the analysis-ready dataset. |
| 4. Analyze | [analyze_data.py](analyze_data.py) | Compares SEA gaming revenue, gamer population, penetration, and growth. |
| 5. Share | [share_data.py](share_data.py), [sea_gaming_revenue_chart.png](sea_gaming_revenue_chart.png), [sea_gaming_players_chart.png](sea_gaming_players_chart.png) | Creates and stores the visualizations used to communicate findings. |
| 6. Act | [act_recommendations.py](act_recommendations.py) | Converts verified findings into recommendations, expected impacts, limitations, and next steps. |

The workflow runs from the raw CSV through cleaning, analysis, visualization, and recommendations. The `.venv` folder is a local development environment and is not part of the analytical dataset.

---

## 1. Ask – Business Task

### Background
Southeast Asia is one of the fastest-growing digital entertainment markets, supported by rising internet access, mobile-first user behavior, and strong demand for gaming, digital payments, and online engagement. The gaming industry in the region continues to expand across mobile games, esports, live services, and digital commerce.

This project uses the DIA Figures dataset to explore gaming demand, market revenue, and growth potential across Southeast Asia and selected countries. The goal is to identify which markets present the strongest opportunity for a business looking to expand, invest, or launch new gaming-related products.

### Business Problem
The business problem is to determine which Southeast Asian market offers the strongest gaming opportunity and which factors are most closely associated with market growth. Without a clear understanding of market size, gamer demand, and growth trends, companies may invest in markets without enough evidence of demand or return potential.

### Objectives
- Identify the Southeast Asian markets with the strongest gaming opportunity
- Compare gaming market size, gamer population, and growth across countries
- Assess whether mobile adoption and digital market maturity align with higher gaming demand
- Provide a data-driven basis for market expansion decisions

### Key Questions
1. Which Southeast Asian market has the largest gaming market revenue and gamer base?
2. Which countries show the strongest gaming growth potential based on revenue and growth rate?
3. What patterns exist between gamer penetration, market size, and digital adoption across the region?
4. Which market characteristics appear to drive stronger gaming demand?
5. What factors influence gaming market opportunity in Southeast Asia?

---

## 2. Prepare – Data Collection

### Data Source
The dataset used in this project is the DIA Figures dataset from Digital in Asia.

- Website: https://digitalinasia.com/data/
- CSV download: https://mcp.digitalinasia.com/data/figures.csv

This dataset contains figures published on Digital in Asia and is described as a free, open collection of market data related to Asia’s digital economy, including gaming, ecommerce, payments, AI, and digital markets.

### Dataset Overview
- Time period:
  - Mixed historical and forecast data, including recent years and future estimate entries
- Number of records:
  - Thousands of rows; the source page states the dataset contains 8,184 sourced figures
- Number of columns:
  - 19 columns
- Data format:
  - CSV file with one figure per row

### Data Credibility
This dataset is credible for market analysis because it includes:
- source title
- source publisher
- source date
- source URL
- DIA page references

Each figure is traceable to an original source, which improves reliability and allows validation against the original publication. The dataset also includes qualifiers such as exact, approx, min, and range, which help interpret the precision of each number.

### Data Limitations and Potential Bias
- The dataset is not a customer-level dataset; it contains aggregated market figures, not individual behavior data
- Some rows are estimates or forecasts, which may introduce uncertainty
- Coverage is not perfectly uniform across all countries and metrics
- Data availability is stronger for some regions or sectors than others
- The dataset reflects Digital in Asia’s editorial focus, which may introduce topic selection bias

### Privacy and Licensing Considerations
The source page states that the dataset is free to use with attribution. Users are expected to credit:
- Source: Digital in Asia (digitalinasia.com)
- The original source named in each row

Because the dataset contains aggregated market data rather than personal information, privacy risk is low. However, proper attribution and compliance with the usage terms are still required.

### Example Python Code
```python
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent

# Load the dataset
df = pd.read_csv(PROJECT_DIR / "dia-figures.csv")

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
```

---

## 3. Process – Data Cleaning

### Tools Used
- Python
- pandas
- Script-based workflow

### Cleaning Steps
1. Handle missing values.
2. Remove or investigate duplicates.
3. Correct data types and formats.
4. Identify invalid values.
5. Standardize data.
6. Create calculated columns if necessary.

### Cleaning Results
The dataset was cleaned to improve reliability and make it easier to analyze. The main cleaning decisions included:

- Removing the introductory source comment line before the CSV header
- Standardizing column names to lowercase snake_case
- Replacing empty strings with missing values
- Converting numeric columns such as value and value_max to numeric types
- Converting source_date to a proper datetime format where possible
- Identifying and removing duplicate rows based on a business key
- Flagging suspicious range values where value_max was lower than value
- Creating calculated fields such as has_range, value_gap, and is_forecast

The full cleaning workflow is implemented in [process_data.py](process_data.py). The example below shows the main logic used to clean the dataset.

```python
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "dia-figures.csv"
OUTPUT_PATH = PROJECT_DIR / "dia_figures_clean.csv"


def load_dataset(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path, comment="#", header=1)
    return df


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
    df = df.replace(r"^\s*$", np.nan, regex=True)

    df["forecast"] = df["forecast"].fillna("no")
    df["value_text"] = df["value_text"].fillna(df["value"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["value_max"] = pd.to_numeric(df["value_max"], errors="coerce")
    df["source_date"] = pd.to_datetime(df["source_date"], errors="coerce")

    key_cols = ["metric", "subject", "period", "source_url", "value"]
    df["duplicate_flag"] = df.duplicated(subset=key_cols, keep=False)
    df = df.drop_duplicates(subset=key_cols, keep="first").copy()

    df["invalid_range_flag"] = np.where(
        df["value_max"].notna() & df["value"].notna() & (df["value_max"] < df["value"]),
        True,
        False,
    )

    df["has_range"] = df["value_max"].notna().astype(int)
    df["value_gap"] = np.where(
        df["value_max"].notna() & df["value"].notna(),
        df["value_max"] - df["value"],
        np.nan,
    )
    df["is_forecast"] = df["forecast"].str.lower().eq("yes").fillna(False)

    return df
```

This cleaning workflow was validated in the project environment. The script successfully processed the dataset with 8184 original rows, removed 161 duplicate rows, and generated a cleaned output file with 8023 cleaned rows at [dia_figures_clean.csv](dia_figures_clean.csv).

---

## 4. Analyze – Data Exploration

### Analysis Method
The analysis approach uses descriptive statistics and market comparison to answer the project questions. I filtered the cleaned dataset to gaming-related metrics and Southeast Asian markets, then compared market size, gamer population, and growth indicators across countries. This makes it possible to identify which markets have scale, which are growing fastest, and which metrics align with stronger market opportunity.

### Key Findings
#### Finding 1
The Southeast Asia gaming market is large and already highly scalable. The dataset includes a combined estimate of roughly 290 million gamers across Cambodia, Indonesia, Malaysia, Myanmar, the Philippines, and Singapore, which shows that the region is not a niche market. This matters because a large active player base creates stronger monetization potential across mobile games, esports, digital payments, and community-based platforms.

This is supported by the code below, which filters the cleaned dataset to SEA gaming-related rows and extracts the combined gamers estimate:

```python
sea_total_gamers = gaming.loc[
    gaming["subject"].eq("Cambodia + Indonesia + Malaysia + Myanmar + Philippines + Singapore"), "value"
]
print("SEA total gamers estimate:", sea_total_gamers.iloc[0])
```

#### Finding 2
Malaysia has a meaningful gaming base and a strong market size relative to its population. The dataset shows about 18.8 million gamers in Malaysia and approximately USD 1.10 billion in gaming market revenue in 2025, with a projected increase to USD 2.29 billion by 2034. This suggests Malaysia is not just a small emerging market, but a mid-sized opportunity with clear upward potential.

This is supported by the following logic, which isolates Malaysia rows and prints the revenue and gamer values:

```python
malaysia = gaming[gaming["subject"].eq("Malaysia")]
malaysia_revenue = malaysia[malaysia["metric"].eq("games_revenue")]
malaysia_gamers = malaysia[malaysia["metric"].eq("gamers")]
print(malaysia_revenue[["period", "value", "value_text"]].drop_duplicates().to_string(index=False))
print(malaysia_gamers[["period", "value", "value_text"]].drop_duplicates().to_string(index=False))
```

#### Finding 3
Gaming intensity is high in multiple SEA markets, which strengthens the case for regional expansion. Malaysia has a stated gaming penetration rate of 53%, while other markets such as Thailand and the Philippines also show high participation. The interpretation is that gaming is mainstream behavior in the region rather than a niche activity, which supports broader product reach and monetization potential.

This is supported by the market comparison logic that selects gamer penetration values across SEA markets:

```python
penetration = gaming[gaming["metric"].eq("gamer_penetration")]
print(penetration[["subject", "period", "value", "value_text"]].drop_duplicates().to_string(index=False))
```

The analysis workflow is implemented in [analyze_data.py](analyze_data.py). The example below shows the main logic used to filter SEA gaming metrics and summarize the most relevant insight areas.

```python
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


def print_findings(df: pd.DataFrame):
    gaming = filter_gaming_rows(df)
    sea_total_gamers = gaming.loc[
        gaming["subject"].eq("Cambodia + Indonesia + Malaysia + Myanmar + Philippines + Singapore"), "value"
    ]
    print("SEA total gamers estimate:", sea_total_gamers.iloc[0])

    malaysia = gaming[gaming["subject"].eq("Malaysia")]
    malaysia_revenue = malaysia[malaysia["metric"].eq("games_revenue")]
    print(malaysia_revenue[["period", "value", "value_text"]].drop_duplicates().to_string(index=False))


if __name__ == "__main__":
    df = load_clean_data(CSV_PATH)
    print_findings(df)
```

This analysis was validated by running the script successfully in the project environment. The output confirmed key values, including the SEA gamers estimate of 290 million and Malaysia’s 2025 gaming revenue of USD 1.10 billion.

---

## 5. Share – Data Visualization

The charts below summarize the SEA gaming opportunity using the cleaned dataset and the latest valid non-forecast figures for each market. They make it easier to communicate the scale of the region and the relative position of Malaysia within the market.

### Figure 1: SEA Gaming Revenue

![SEA gaming revenue chart](sea_gaming_revenue_chart.png)

Figure 1. Gaming market revenue by selected SEA market in USD millions using 2025 non-forecast values.

The following code prepares the revenue data and produces Figure 1:

```python
revenue = (
    sea_df[sea_df["metric"].eq("games_revenue")]
    .dropna(subset=["value"])
    .loc[lambda rows: rows["period"].eq(2025)]
    .sort_values("value")
    .drop_duplicates(subset=["subject"], keep="last")
    .sort_values("value")
)

plt.figure(figsize=(10, 6))
plt.bar(revenue["subject"], revenue["value"] / 1_000_000, color="steelblue")
plt.title("Gaming Market Revenue by SEA Market (USD millions)")
plt.ylabel("Revenue (USD millions)")
plt.xlabel("Market")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig("sea_gaming_revenue_chart.png", dpi=200)
plt.close()
```

### Figure 2: Estimated Gamers

![SEA gaming players chart](sea_gaming_players_chart.png)

Figure 2. Estimated gamers by selected SEA market in millions using 2025 non-forecast values.

The following code prepares the gamer-count data and produces Figure 2:

```python
players = (
    sea_df[sea_df["metric"].eq("gamers")]
    .dropna(subset=["value"])
    .loc[lambda rows: rows["period"].eq(2025)]
    .sort_values("value")
    .drop_duplicates(subset=["subject"], keep="last")
    .sort_values("value")
)

plt.figure(figsize=(10, 6))
plt.bar(players["subject"], players["value"] / 1_000_000, color="darkgreen")
plt.title("Estimated Gamers by SEA Market (millions)")
plt.ylabel("Gamers (millions)")
plt.xlabel("Market")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig("sea_gaming_players_chart.png", dpi=200)
plt.close()
```

### Shared setup used by both figures

```python
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "dia_figures_clean.csv"
SEA_MARKETS = [
    "Southeast Asia", "Malaysia", "Thailand", "Indonesia",
    "Vietnam", "Philippines", "Singapore",
]

df = pd.read_csv(CSV_PATH)
df["period"] = pd.to_numeric(df["period"], errors="coerce")
df["value"] = pd.to_numeric(df["value"], errors="coerce")
df["is_forecast"] = df["is_forecast"].fillna(False)
sea_df = df[df["subject"].isin(SEA_MARKETS) & ~df["is_forecast"]].copy()
```

The complete implementation is available in [share_data.py](share_data.py).

### Key takeaways
- Southeast Asia is already a large gaming market, with roughly 290 million gamers and USD 5.6 billion in gaming revenue in the latest comparable dataset values.
- Malaysia remains a meaningful growth market, with about 18.8 million gamers and USD 1.10 billion in gaming revenue in 2025.
- Indonesia, the Philippines, and Thailand all show strong scale, making SEA a region with both breadth and monetization potential.
- The regional picture supports expansion opportunities for gaming platforms, publishers, digital commerce, and esports-focused products.

---

## 6. Act – Recommendations

### Recommendations
1. **Use a regional SEA launch plan with localized country priorities.** Approximately 290 million gamers and USD 5.6 billion in 2025 gaming revenue indicate that the region has meaningful scale. Stakeholders should prioritize markets by demand, strategic fit, and validated unit economics rather than using one identical launch strategy for every country.
2. **Run Malaysia as a controlled market-entry pilot.** Malaysia has about 18.8 million gamers, USD 1.10 billion in 2025 gaming revenue, reported gamer penetration of approximately 53%, and about 19.7% of the reported regional gaming revenue. A focused pilot can test demand and localization before committing to a broader expansion.
3. **Localize the product and expand only after measured results.** Adapt content, language, pricing, and payment options for the pilot market. Track downloads, activation, retention, average revenue per user, and acquisition cost before increasing investment.

### How Stakeholders Can Use the Findings
- **Product teams:** Prioritize language, content, device performance, and payment localization requirements.
- **Marketing teams:** Select initial markets and compare paid, organic, creator, and esports acquisition channels.
- **Finance teams:** Establish investment gates based on acquisition cost, conversion, retention, and revenue per user.
- **Leadership:** Use the analysis for market screening and pilot approval rather than as a final investment forecast.

### Expected Impact
A staged launch can reduce market-entry risk, improve product-market fit, and direct investment toward markets with demonstrated gaming demand. Testing Malaysia first may also produce country-level evidence that can guide later expansion into larger markets such as Indonesia, the Philippines, and Thailand.

### Limitations
- The dataset contains aggregated market figures, not customer-level behavior.
- Revenue and gamer estimates come from different original sources and may use different definitions.
- The analysis does not establish profitability, competitive intensity, acquisition cost, retention, or customer lifetime value.
- Some source values are estimates or forecasts, and country coverage is not uniform.
- Correlation and market size do not prove that a product launch will succeed.

### Further Analysis
Future investigation should include primary customer research, competitor analysis, country-level pricing and payment research, acquisition-channel tests, retention cohorts, average revenue per paying user, customer lifetime value, and a comparison of platform revenue shares and regulatory requirements.

The complete recommendation workflow is implemented in [act_recommendations.py](act_recommendations.py). This snippet shows how the Step 6 values are extracted and converted into an evidence-based recommendation:

```python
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


sea_revenue = get_2025_value(df, "Southeast Asia", "games_revenue")
sea_gamers = get_2025_value(df, "Southeast Asia", "gamers")
malaysia_revenue = get_2025_value(df, "Malaysia", "games_revenue")
malaysia_gamers = get_2025_value(df, "Malaysia", "gamers")
malaysia_share = malaysia_revenue / sea_revenue
```

Run `act_recommendations.py` to print the recommendations, stakeholder uses, expected impact, limitations, and proposed further analysis from the verified 2025 values.

---

## Tools and Technologies
- **Python 3.14:** Data cleaning, analysis, visualization, and recommendation generation
- **pandas:** CSV loading, filtering, data cleaning, numeric conversion, and aggregation
- **NumPy:** Missing-value handling and calculated cleaning flags
- **Matplotlib:** Bar-chart generation for the Share section
- **VS Code:** Script editing and project development
- **GitHub Copilot (MAI Code 2):** AI assistance for dataset interpretation, Python code development, debugging, analysis, documentation, and visualization generation
- **ChatGPT:** AI assistance for developing the Google Data Analytics case-study template and structuring the six-stage report
- **CSV / Markdown / PNG:** Input data, project reporting, and visualization outputs

### AI Use Disclosure
GitHub Copilot using the **MAI Code 2** model was used for dataset interpretation, Python development and debugging, visualization generation, analysis, and README documentation. **ChatGPT** was used to help develop the project template and organize the report into the six Google Data Analytics stages. Reported figures and script behavior were checked against the cleaned project dataset. The final analysis, assumptions, limitations, and recommendations must still be evaluated in context, and AI assistance does not replace verification against the original data sources.

## References
- Digital in Asia, **DIA Figures dataset:** https://digitalinasia.com/data/
- Digital in Asia, **CSV download:** https://mcp.digitalinasia.com/data/figures.csv
- Digital in Asia, **original source references:** Recorded in the dataset's `dia_pages` and `source_url` columns
- Google, **Google Data Analytics Capstone course:** https://www.coursera.org/learn/google-data-analytics-capstone
- pandas documentation: https://pandas.pydata.org/docs/
- NumPy documentation: https://numpy.org/doc/
- Matplotlib documentation: https://matplotlib.org/stable/
- Project scripts: [process_data.py](process_data.py), [analyze_data.py](analyze_data.py), [share_data.py](share_data.py), and [act_recommendations.py](act_recommendations.py)

## Project Scope
This analysis focuses on gaming market opportunity in Southeast Asia, with a particular emphasis on countries where the dataset offers the strongest coverage and the most relevant comparables. The project uses market-level indicators to identify opportunity patterns and compare countries using a consistent framework.

## Coursera Certificate
https://coursera.org/share/940697763152ca8fde0115081e55fef7
