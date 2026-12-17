"""
Task 3: Country-Wise Netflix Content Analysis
Aggregates Netflix catalog counts by country, compares Movie vs TV Show mixes,
exports country rankings, and plots the top 10 producing countries.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "Task_1_Data_Cleaning" / "netflix_cleaned.csv"
OUT_DIR = Path(__file__).resolve().parent
RANKINGS_CSV = OUT_DIR / "country_rankings.csv"
CHART_FILE = OUT_DIR / "task3_country_analysis.png"
SUMMARY_FILE = OUT_DIR / "task3_country_summary.txt"


def plot_top_countries(rankings, output_path, top_n=10):
    plt.style.use("seaborn-v0_8-whitegrid")
    top_df = rankings.head(top_n).iloc[::-1]  # reverse so #1 stays on top

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7.5), dpi=150)
    fig.patch.set_facecolor("#FAFAFA")
    fig.suptitle(f"Top {top_n} Content-Producing Countries on Netflix", fontsize=17, fontweight="bold", y=0.97)

    # Left: total titles per country
    colors = ["#E50914" if i == len(top_df) - 1 else "#4A4E69" for i in range(len(top_df))]
    bars = ax1.barh(top_df["country"], top_df["Total_Titles"], color=colors, height=0.65)
    ax1.set_title("Total Titles & Known Catalog Share", fontsize=13, fontweight="bold", pad=12)
    ax1.set_xlabel("Number of Titles")
    ax1.set_xlim(0, top_df["Total_Titles"].max() * 1.24)
    for bar, total, share in zip(bars, top_df["Total_Titles"], top_df["Catalog_Share_Pct"]):
        ax1.text(
            total + 45,
            bar.get_y() + bar.get_height() / 2,
            f"{int(total):,} ({share:.1f}%)",
            va="center",
            fontsize=9.5,
            fontweight="bold",
        )

    # Right: stacked Movies vs TV Shows
    ax2.barh(top_df["country"], top_df["Movie"], color="#E50914", height=0.65, label="Movies")
    ax2.barh(top_df["country"], top_df["TV Show"], left=top_df["Movie"], color="#221F1F", height=0.65, label="TV Shows")
    ax2.set_title("Content Format Mix (Movies vs. TV Shows)", fontsize=13, fontweight="bold", pad=12)
    ax2.set_xlabel("Number of Titles")
    ax2.set_xlim(0, top_df["Total_Titles"].max() * 1.15)
    ax2.legend(loc="lower right", frameon=True, facecolor="white")

    top3_share = rankings.head(3)["Catalog_Share_Pct"].sum()
    fig.text(
        0.5,
        0.015,
        f"Insight: The top 3 countries (US, India, UK) supply {top3_share:.1f}% of known-country titles; "
        "India is Movie-heavy (92.3%), whereas Pakistan, Japan & South Korea lean heavily toward TV Shows.",
        ha="center",
        fontsize=10,
        style="italic",
        color="#333333",
    )

    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    plt.savefig(output_path, dpi=150)
    plt.close(fig)


def main():
    df = pd.read_csv(CLEAN_CSV)
    df["country"] = df["country"].astype(str).str.strip()

    # Keep 'Unknown' separate so missing country metadata doesn't enter top rankings
    unknown_count = int((df["country"] == "Unknown").sum())
    known_df = df[df["country"] != "Unknown"]
    print(f"Loaded {len(df):,} titles ({known_df['country'].nunique()} known countries, {unknown_count} unknown)")

    rankings = known_df.groupby(["country", "type"]).size().unstack(fill_value=0)
    rankings["Total_Titles"] = rankings["Movie"] + rankings["TV Show"]
    rankings = rankings.sort_values("Total_Titles", ascending=False).reset_index()

    total_known = rankings["Total_Titles"].sum()
    rankings["Catalog_Share_Pct"] = (rankings["Total_Titles"] / total_known * 100).round(2)
    rankings["Movie_Share_Pct"] = (rankings["Movie"] / rankings["Total_Titles"] * 100).round(1)
    rankings["TV_Show_Share_Pct"] = (rankings["TV Show"] / rankings["Total_Titles"] * 100).round(1)
    rankings.insert(0, "Rank", range(1, len(rankings) + 1))

    rankings.to_csv(RANKINGS_CSV, index=False, encoding="utf-8")
    plot_top_countries(rankings, CHART_FILE, top_n=10)
    print(f"Saved {RANKINGS_CSV.name} and {CHART_FILE.name}")

    top5_share = rankings.head(5)["Catalog_Share_Pct"].sum()
    top10_share = rankings.head(10)["Catalog_Share_Pct"].sum()
    tv_heavy = rankings.head(10)[rankings.head(10)["TV_Show_Share_Pct"] > 50]["country"].tolist()

    lines = [
        "Task 3 - Country-Wise Content Analysis Summary",
        "-" * 48,
        f"Known countries : {len(rankings)} (excluded {unknown_count} 'Unknown' rows)",
        f"Top 5 share     : {top5_share:.2f}%",
        f"Top 10 share    : {top10_share:.2f}%",
        "",
        "Top 10 Countries:",
    ]
    for _, r in rankings.head(10).iterrows():
        lines.append(
            f"  #{int(r['Rank']):>2} {r['country']:<15} | Total: {int(r['Total_Titles']):>4} "
            f"({r['Catalog_Share_Pct']:>5.2f}%) | Movies: {int(r['Movie']):>4} | TV Shows: {int(r['TV Show']):>3}"
        )
    lines.extend([
        "",
        "Key Takeaways:",
        f"- US, India, and UK account for {rankings.head(3)['Catalog_Share_Pct'].sum():.1f}% of known-country titles.",
        "- India (92.3% Movies) and the US (73.9% Movies) are predominantly film markets.",
        f"- Among the Top 10, {', '.join(tv_heavy)} produce more TV Shows than Movies.",
    ])
    SUMMARY_FILE.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
