"""
Task 1: Netflix Data Cleaning & Preparation
Loads the raw Netflix dataset, fixes missing values and duplicates,
standardizes key columns, and exports the cleaned CSV for analysis.
"""

from pathlib import Path
import re
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_CSV = BASE_DIR / "Dataset.csv"
OUT_DIR = Path(__file__).resolve().parent
CLEAN_CSV = OUT_DIR / "netflix_cleaned.csv"
SUMMARY_FILE = OUT_DIR / "task1_cleaning_summary.txt"


def clean_whitespace(val):
    if pd.isna(val):
        return val
    # Remove non-breaking spaces (\xa0) and collapse multiple spaces into one
    text = str(val).replace("\xa0", " ").strip()
    return re.sub(r"\s{2,}", " ", text)


def map_audience_group(rating):
    groups = {
        "TV-Y": "Kids",
        "TV-Y7": "Kids",
        "TV-Y7-FV": "Kids",
        "G": "Kids & Family",
        "TV-G": "Kids & Family",
        "PG": "Family / Parental Guidance",
        "TV-PG": "Family / Parental Guidance",
        "PG-13": "Teens",
        "TV-14": "Teens",
        "R": "Adults",
        "TV-MA": "Adults",
        "NC-17": "Adults",
        "NR": "Unrated",
    }
    return groups.get(rating, "Other")


def main():
    # 1. Load raw data
    df = pd.read_csv(RAW_CSV)
    raw_rows, raw_cols = df.shape
    print(f"Loaded Dataset.csv: {raw_rows} rows, {raw_cols} columns")

    # 2. Detect hidden missing values stored as "Not Given" or blank strings
    placeholders = {"not given", "n/a", "na", "null", "none", ""}
    text_cols = df.select_dtypes(include="object").columns

    for col in text_cols:
        cleaned_lower = (
            df[col].astype(str).str.replace("\xa0", " ", regex=False).str.strip().str.lower()
        )
        df.loc[cleaned_lower.isin(placeholders), col] = pd.NA

    missing_before = df.isna().sum()
    print("\nMissing values found (after converting 'Not Given'):")
    print(missing_before[missing_before > 0].to_string())

    # Fill missing director and country with 'Unknown' instead of dropping ~2,600 rows
    df["director"] = df["director"].fillna("Unknown")
    df["country"] = df["country"].fillna("Unknown")
    df = df.dropna(subset=["show_id", "type", "title"])

    # 3. Clean text formatting before checking duplicates
    # (Cleaning first catches duplicates that only differ by trailing spaces)
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].apply(clean_whitespace)

    df["listed_in"] = df["listed_in"].str.replace(r"\s*,\s*", ", ", regex=True)

    # Check duplicates across all content columns (ignoring show_id)
    content_cols = [c for c in df.columns if c != "show_id"]
    dup_count = int(df.duplicated(subset=content_cols).sum())
    df = df.drop_duplicates(subset=content_cols, keep="first").reset_index(drop=True)
    print(f"\nRemoved {dup_count} duplicate content records. Rows left: {len(df)}")

    # 4. Standardize type, country, rating, dates, and duration
    type_lookup = {
        "movie": "Movie",
        "movies": "Movie",
        "tv show": "TV Show",
        "tv shows": "TV Show",
    }
    df["type"] = df["type"].str.lower().map(type_lookup).fillna(df["type"].str.title())
    df["country"] = df["country"].apply(lambda c: "Unknown" if c.lower() == "unknown" else c.title())

    # Merge 'UR' (Unrated) with 'NR' (Not Rated) since both represent unrated titles
    df["rating"] = df["rating"].str.upper().replace({"UR": "NR"})
    df["audience_group"] = df["rating"].apply(map_audience_group)

    parsed_dates = pd.to_datetime(df["date_added"], errors="coerce")
    df["date_added"] = parsed_dates.dt.strftime("%Y-%m-%d")
    df["added_year"] = parsed_dates.dt.year.astype("Int64")
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce").astype("Int64")
    df["duration_value"] = pd.to_numeric(
        df["duration"].str.extract(r"(\d+)")[0], errors="coerce"
    ).astype("Int64")

    # 5. Export cleaned dataset and summary
    df.to_csv(CLEAN_CSV, index=False, encoding="utf-8")
    print(f"Saved cleaned dataset to {CLEAN_CSV.name} ({df.shape[0]} rows, {df.shape[1]} cols)")

    summary_lines = [
        "Task 1 - Netflix Data Cleaning Summary",
        "-" * 40,
        f"Raw shape          : {raw_rows} rows x {raw_cols} cols",
        f"Cleaned shape      : {df.shape[0]} rows x {df.shape[1]} cols",
        f"Duplicates removed : {dup_count} (matched across content fields excluding show_id)",
        f"Director imputed   : {int(missing_before.get('director', 0))} ('Not Given' -> 'Unknown')",
        f"Country imputed    : {int(missing_before.get('country', 0))} ('Not Given' -> 'Unknown')",
        f"Remaining nulls    : {int(df.isna().sum().sum())}",
        f"Content types      : {df['type'].value_counts().to_dict()}",
    ]
    SUMMARY_FILE.write_text("\n".join(summary_lines), encoding="utf-8")


if __name__ == "__main__":
    main()
