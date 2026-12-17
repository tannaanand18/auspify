# Netflix Data Analysis Using Python

Completed tasks for the **Auspify Technologies – Data Analysis Using Python Internship Program** (4-Week Practical Learning Program).

## Repository Structure

```text
├── Dataset.csv                                  # Raw Netflix catalog dataset (8,790 rows)
├── requirements.txt                             # Python dependencies
├── Task_1_Data_Cleaning/
│   ├── task1_data_cleaning.py                   # Data cleaning & standardization pipeline
│   ├── netflix_cleaned.csv                      # Cleaned dataset (8,786 rows, 13 columns)
│   └── task1_cleaning_summary.txt
├── Task_2_Content_Type_Analysis/
│   ├── task2_content_type_dashboard.py          # Movies vs. TV Shows analysis & 4-panel chart
│   ├── task2_content_type_dashboard.png
│   └── task2_content_type_summary.txt
├── Task_3_Country_Wise_Analysis/
│   ├── task3_country_analysis.py                # Country-level aggregation & rankings
│   ├── country_rankings.csv                     # Ranked breakdown across 85 known countries
│   ├── task3_country_analysis.png
│   └── task3_country_summary.txt
└── Task_4_Release_Year_Trends/
    ├── task4_release_year_trends.py             # Release year time-series & YoY trend analysis
    ├── yearly_release_trends.csv                # Yearly counts & YoY growth (1925–2021)
    ├── task4_release_year_trends.png
    └── task4_trend_summary.txt
```

## How to Run

1. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the scripts in sequence (Task 1 generates the cleaned CSV used by Tasks 2–4):
   ```bash
   python Task_1_Data_Cleaning/task1_data_cleaning.py
   python Task_2_Content_Type_Analysis/task2_content_type_dashboard.py
   python Task_3_Country_Wise_Analysis/task3_country_analysis.py
   python Task_4_Release_Year_Trends/task4_release_year_trends.py
   ```

---

## Completed Tasks & Key Results

### Task 1: Netflix Data Cleaning & Preparation
- Detected and imputed disguised missing values stored as `"Not Given"` (`2,588` in `director`, `287` in `country`) with `"Unknown"`.
- Cleaned trailing non-breaking spaces (`\xa0`) and irregular spacing in titles/genres, then removed `4` duplicate content entries (`8,790` -> `8,786` rows).
- Standardized `type`, `country`, `rating` (merged `UR` into `NR`), converted `date_added` to `YYYY-MM-DD`, and extracted helper fields (`audience_group`, `added_year`, `duration_value`).

### Task 2: Content Type Analysis Dashboard
- **Movies:** `6,123` (`69.69%`) | **TV Shows:** `2,663` (`30.31%`) — roughly a `2.3 : 1` ratio.
- Average movie runtime is `99.6` minutes (median `98.0` minutes), while `67.2%` of TV Shows run for a single season.

![Content Type Analysis Dashboard](Task_2_Content_Type_Analysis/task2_content_type_dashboard.png)

### Task 3: Country-Wise Content Analysis
- Analyzed `85` known countries (separating `287` `"Unknown"` rows).
- **Top 5 producers:** United States (`3,240`), India (`1,056`), United Kingdom (`638`), Pakistan (`420`), and Canada (`271`).
- India (`92.3%` Movies) and the US (`73.9%` Movies) are strongly movie-focused, whereas Pakistan (`83.1%`), South Korea (`77.1%`), and Japan (`66.4%`) lean heavily toward TV Shows.

![Country-Wise Content Analysis](Task_3_Country_Wise_Analysis/task3_country_analysis.png)

### Task 4: Trend Analysis by Release Year
- `70.6%` of titles in the catalog were released between `2015` and `2021`.
- Overall releases peaked in **2018** (`1,144` titles) and declined afterward, while TV Shows kept growing until `2020` (`436`) and surpassed Movies in `2021` (`315` vs. `277`).

![Release Year Trends](Task_4_Release_Year_Trends/task4_release_year_trends.png)
