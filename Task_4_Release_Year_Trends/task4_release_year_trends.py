"""
Task 4: Trend Analysis by Release Year
Tracks how Netflix content releases changed over time, calculates YoY growth,
compares Movie vs TV Show trends, and plots key release milestones.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "Task_1_Data_Cleaning" / "netflix_cleaned.csv"
OUT_DIR = Path(__file__).resolve().parent
TRENDS_CSV = OUT_DIR / "yearly_release_trends.csv"
CHART_FILE = OUT_DIR / "task4_release_year_trends.png"
SUMMARY_FILE = OUT_DIR / "task4_trend_summary.txt"


def plot_release_trends(yearly, peak_year, peak_total, output_path):
    plt.style.use("seaborn-v0_8-whitegrid")
    modern = yearly[yearly["release_year"] >= 2000]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 10), dpi=150)
    fig.patch.set_facecolor("#FAFAFA")
    fig.suptitle("Netflix Content Release Trends Over Time (2000–2021)", fontsize=17, fontweight="bold", y=0.97)

    # Top panel: overall yearly releases
    ax1.plot(modern["release_year"], modern["Total_Titles"], color="#141414", lw=2.6, marker="o", ms=5.5, label="Total Releases")
    ax1.fill_between(modern["release_year"], modern["Total_Titles"], color="#E50914", alpha=0.14)
    ax1.axvspan(2018, 2021, color="#FFB703", alpha=0.15, label="Post-2018 Decline Phase")

    ax1.annotate(
        f"Peak: {peak_year}\n({peak_total:,} titles)",
        xy=(peak_year, peak_total),
        xytext=(2014.3, peak_total + 40),
        arrowprops={"arrowstyle": "->", "color": "#E50914", "lw": 1.6},
        fontsize=10,
        fontweight="bold",
        color="#E50914",
        bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#E50914"},
    )
    ax1.set_title("Total Netflix Titles by Release Year", fontsize=13, fontweight="bold", pad=10)
    ax1.set_ylabel("Number of Titles")
    ax1.set_ylim(0, peak_total * 1.18)
    ax1.set_xticks(range(2000, 2022, 2))
    ax1.legend(loc="upper left", frameon=True, facecolor="white")

    # Bottom panel: Movies vs TV Shows
    ax2.plot(modern["release_year"], modern["Movie"], color="#E50914", lw=2.5, marker="s", ms=5, label="Movies")
    ax2.plot(modern["release_year"], modern["TV Show"], color="#0077B6", lw=2.5, marker="^", ms=5.5, label="TV Shows")

    row_2021 = modern[modern["release_year"] == 2021].iloc[0]
    ax2.annotate(
        f"2021 Crossover:\nTV Shows ({int(row_2021['TV Show'])}) > Movies ({int(row_2021['Movie'])})",
        xy=(2021, int(row_2021["TV Show"])),
        xytext=(2015.4, 95),
        arrowprops={"arrowstyle": "->", "color": "#0077B6", "lw": 1.6},
        fontsize=10,
        fontweight="bold",
        color="#0077B6",
        bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#0077B6"},
    )
    ax2.set_title("Movies vs. TV Shows Release Trend", fontsize=13, fontweight="bold", pad=10)
    ax2.set_xlabel("Release Year")
    ax2.set_ylabel("Number of Titles")
    ax2.set_xticks(range(2000, 2022, 2))
    ax2.legend(loc="upper left", frameon=True, facecolor="white")

    recent_pct = round(yearly[yearly["release_year"] >= 2015]["Total_Titles"].sum() / yearly["Total_Titles"].sum() * 100, 1)
    fig.text(
        0.5,
        0.015,
        f"Insight: {recent_pct}% of the catalog was released in 2015 or later; total releases peaked in 2018 (1,144), "
        "while TV Shows overtook Movies in 2021.",
        ha="center",
        fontsize=10,
        style="italic",
        color="#333333",
    )

    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    plt.savefig(output_path, dpi=150)
    plt.close(fig)


def main():
    df = pd.read_csv(CLEAN_CSV)

    yearly = df.groupby(["release_year", "type"]).size().unstack(fill_value=0).sort_index().reset_index()
    yearly["Total_Titles"] = yearly["Movie"] + yearly["TV Show"]
    yearly["YoY_Change"] = yearly["Total_Titles"].diff()
    yearly["YoY_Growth_Pct"] = (yearly["Total_Titles"].pct_change() * 100).round(2)
    yearly["TV_Show_Share_Pct"] = (yearly["TV Show"] / yearly["Total_Titles"] * 100).round(1)

    peak_row = yearly.loc[yearly["Total_Titles"].idxmax()]
    peak_year = int(peak_row["release_year"])
    peak_total = int(peak_row["Total_Titles"])
    movie_peak = yearly.loc[yearly["Movie"].idxmax()]
    tv_peak = yearly.loc[yearly["TV Show"].idxmax()]

    recent = yearly[yearly["release_year"] >= 2010]
    best_jump = recent.loc[recent["YoY_Change"].idxmax()]
    recent_total = int(yearly[yearly["release_year"] >= 2015]["Total_Titles"].sum())
    recent_pct = round(recent_total / int(yearly["Total_Titles"].sum()) * 100, 1)

    yearly.to_csv(TRENDS_CSV, index=False, encoding="utf-8")
    plot_release_trends(yearly, peak_year, peak_total, CHART_FILE)
    print(f"Peak release year: {peak_year} ({peak_total:,} titles). Saved {TRENDS_CSV.name} and {CHART_FILE.name}")

    lines = [
        "Task 4 - Release Year Trend Analysis Summary",
        "-" * 46,
        f"Year span          : {int(yearly['release_year'].min())} - {int(yearly['release_year'].max())}",
        f"2015-2021 releases : {recent_total:,} ({recent_pct}% of catalog)",
        f"Overall peak year  : {peak_year} ({peak_total:,} titles)",
        f"Movie peak year    : {int(movie_peak['release_year'])} ({int(movie_peak['Movie']):,} Movies)",
        f"TV Show peak year  : {int(tv_peak['release_year'])} ({int(tv_peak['TV Show']):,} TV Shows)",
        "",
        "2015-2021 Breakdown:",
    ]
    for _, r in yearly[yearly["release_year"] >= 2015].iterrows():
        yoy = "N/A" if pd.isna(r["YoY_Growth_Pct"]) else f"{r['YoY_Growth_Pct']:+.1f}%"
        lines.append(
            f"  {int(r['release_year'])}: Total={int(r['Total_Titles']):>4} ({yoy:>7}) | "
            f"Movies={int(r['Movie']):>3} | TV Shows={int(r['TV Show']):>3} ({r['TV_Show_Share_Pct']:>4.1f}% TV)"
        )
    lines.extend([
        "",
        "Key Observations:",
        f"- Releases surged between 2014 and 2018, with the largest jump in {int(best_jump['release_year'])} (+{int(best_jump['YoY_Change'])} titles).",
        "- Total releases declined after 2018 (pandemic production delays + Dataset.csv ending Sept 2021).",
        "- TV Shows kept expanding through 2020 and surpassed Movies in 2021 (315 vs 277).",
    ])
    SUMMARY_FILE.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
