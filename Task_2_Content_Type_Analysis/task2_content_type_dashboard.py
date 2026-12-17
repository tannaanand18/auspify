"""
Task 2: Content Type Analysis Dashboard
Analyzes the distribution of Movies vs TV Shows on Netflix and generates
a 4-panel Matplotlib dashboard with summary insights.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "Task_1_Data_Cleaning" / "netflix_cleaned.csv"
OUT_DIR = Path(__file__).resolve().parent
CHART_FILE = OUT_DIR / "task2_content_type_dashboard.png"
SUMMARY_FILE = OUT_DIR / "task2_content_type_summary.txt"


def build_dashboard(df, counts, shares, movie_durations, season_counts, output_path):
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(14, 10), dpi=150)
    fig.patch.set_facecolor("#FAFAFA")
    fig.suptitle("Netflix Content Type Analysis Dashboard", fontsize=18, fontweight="bold", y=0.97)

    labels = counts.index.tolist()
    values = counts.values.tolist()
    palette = ["#E50914", "#221F1F"]

    # 1. Total count bar chart
    ax1 = axes[0, 0]
    bars = ax1.bar(labels, values, color=palette, width=0.52)
    ax1.set_title("Total Titles by Content Type", fontsize=13, fontweight="bold", pad=12)
    ax1.set_ylabel("Number of Titles")
    ax1.set_ylim(0, max(values) * 1.16)
    for bar, val, pct in zip(bars, values, shares.values):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            val + 140,
            f"{val:,}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )

    # 2. Content share donut chart
    ax2 = axes[0, 1]
    _, _, autotexts = ax2.pie(
        values,
        labels=labels,
        autopct="%1.1f%%",
        startangle=90,
        colors=palette,
        pctdistance=0.76,
        wedgeprops={"width": 0.44, "edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 11, "fontweight": "bold"},
    )
    for txt in autotexts:
        txt.set_color("white")
    ax2.text(0, 0, f"Total\n{len(df):,}", ha="center", va="center", fontsize=13, fontweight="bold")
    ax2.set_title("Catalog Share: Movies vs. TV Shows", fontsize=13, fontweight="bold", pad=12)

    # 3. Movie runtime distribution
    ax3 = axes[1, 0]
    mean_min = round(float(movie_durations.mean()), 1)
    median_min = round(float(movie_durations.median()), 1)
    ax3.hist(movie_durations, bins=30, color="#E50914", alpha=0.85, edgecolor="white")
    ax3.axvline(mean_min, color="#141414", linestyle="--", lw=1.8, label=f"Mean: {mean_min} min")
    ax3.axvline(median_min, color="#0077B6", linestyle=":", lw=2.0, label=f"Median: {median_min} min")
    ax3.set_title("Movie Runtime Distribution (Minutes)", fontsize=13, fontweight="bold", pad=12)
    ax3.set_xlabel("Duration (Minutes)")
    ax3.set_ylabel("Number of Movies")
    ax3.legend(frameon=True, facecolor="white")

    # 4. TV show seasons distribution (1-5 and 6+)
    ax4 = axes[1, 1]
    first_five = season_counts[season_counts.index <= 5]
    six_plus = int(season_counts[season_counts.index >= 6].sum())
    s_labels = [f"{int(s)} Season" if s == 1 else f"{int(s)} Seasons" for s in first_five.index]
    s_vals = first_five.values.tolist()
    if six_plus > 0:
        s_labels.append("6+ Seasons")
        s_vals.append(six_plus)

    s_bars = ax4.bar(s_labels, s_vals, color="#221F1F", alpha=0.9, width=0.6)
    ax4.set_title("TV Show Longevity by Number of Seasons", fontsize=13, fontweight="bold", pad=12)
    ax4.set_ylabel("Number of TV Shows")
    ax4.set_ylim(0, max(s_vals) * 1.15)
    ax4.tick_params(axis="x", rotation=20)
    for bar, val in zip(s_bars, s_vals):
        ax4.text(bar.get_x() + bar.get_width() / 2, val + 35, f"{val:,}", ha="center", va="bottom", fontsize=10, fontweight="bold")

    ratio = round(counts["Movie"] / counts["TV Show"], 2)
    one_season_pct = round(season_counts.get(1, 0) / counts["TV Show"] * 100, 1)
    fig.text(
        0.5,
        0.015,
        f"Insight: Movies make up {shares['Movie']:.1f}% of Netflix's catalog ({ratio}x TV Shows); "
        f"{one_season_pct}% of TV Shows run for only 1 season.",
        ha="center",
        fontsize=10.5,
        style="italic",
        color="#333333",
    )

    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    plt.savefig(output_path, dpi=150)
    plt.close(fig)


def main():
    df = pd.read_csv(CLEAN_CSV)
    print(f"Loaded cleaned dataset: {len(df):,} rows")

    counts = df["type"].value_counts()
    shares = (df["type"].value_counts(normalize=True) * 100).round(2)

    movies = df[df["type"] == "Movie"]
    tv_shows = df[df["type"] == "TV Show"]
    movie_durations = movies["duration_value"].dropna()
    season_counts = tv_shows["duration_value"].value_counts().sort_index()

    ratio = round(counts["Movie"] / counts["TV Show"], 2)
    mean_min = round(float(movie_durations.mean()), 1)
    median_min = round(float(movie_durations.median()), 1)
    one_season = int(season_counts.get(1, 0))
    one_season_pct = round(one_season / len(tv_shows) * 100, 1)

    print(f"Movies: {counts['Movie']:,} ({shares['Movie']}%) | TV Shows: {counts['TV Show']:,} ({shares['TV Show']}%)")

    build_dashboard(df, counts, shares, movie_durations, season_counts, CHART_FILE)
    print(f"Saved dashboard to {CHART_FILE.name}")

    summary = [
        "Task 2 - Content Type Analysis Summary",
        "-" * 40,
        f"Total titles      : {len(df):,}",
        f"Movies            : {counts['Movie']:,} ({shares['Movie']:.2f}%)",
        f"TV Shows          : {counts['TV Show']:,} ({shares['TV Show']:.2f}%)",
        f"Movie-to-TV ratio : {ratio} : 1",
        f"Avg movie runtime : {mean_min} min (Median: {median_min} min)",
        f"1-season TV shows : {one_season:,} ({one_season_pct}% of TV Shows)",
        "",
        "Key Findings:",
        "- Netflix's library is predominantly Movies (~70% vs ~30% TV Shows).",
        "- Movie lengths cluster around standard feature runtimes (~90-115 minutes).",
        "- Around two-thirds of TV Shows have only a single season.",
    ]
    SUMMARY_FILE.write_text("\n".join(summary), encoding="utf-8")


if __name__ == "__main__":
    main()
