"""Shared data loading and feature-engineering helpers for the Netflix project."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

RATING_AUDIENCE_MAP: dict[str, str] = {
    "TV-Y7": "Kids & Family",
    "TV-G": "Kids & Family",
    "PG": "Kids & Family",
    "TV-PG": "Teens & General",
    "PG-13": "Teens & General",
    "TV-14": "Teens & General",
    "R": "Mature (17+)",
    "TV-MA": "Mature (17+)",
}

RATING_ORDER: list[str] = [
    "TV-MA",
    "TV-14",
    "TV-PG",
    "PG-13",
    "R",
    "TV-G",
    "TV-Y7",
    "PG",
]

VIBRANT_PALETTE: list[str] = [
    "#E50914",  # Netflix Crimson
    "#00D4FF",  # Electric Cyan
    "#FFB800",  # Solar Amber
    "#9D4EDD",  # Neon Violet
    "#06D6A0",  # Mint Emerald
    "#FF5E5B",  # Coral Red
    "#3A86FF",  # Vivid Azure
    "#FF006E",  # Magenta Pop
    "#FB5607",  # Tangerine
    "#8AC926",  # Lime Spark
]


def _parse_genre_list(raw_genres: object) -> list[str]:
    """Split comma-separated genres and preserve order without duplicates."""
    if pd.isna(raw_genres):
        return []
    seen: set[str] = set()
    cleaned: list[str] = []
    for item in str(raw_genres).split(","):
        genre = item.strip()
        if genre and genre not in seen:
            seen.add(genre)
            cleaned.append(genre)
    return cleaned


def load_netflix_data(csv_path: str | Path = "data/netflix_titles.csv") -> pd.DataFrame:
    """Load and enrich the Netflix Movies & TV Shows dataset."""
    path = Path(csv_path)
    df = pd.read_csv(path)

    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    df["added_year"] = df["date_added"].dt.year
    df["added_month"] = df["date_added"].dt.month_name()
    df["added_lag_years"] = (df["added_year"] - df["release_year"]).clip(lower=0)

    df["genre_list"] = df["genres"].apply(_parse_genre_list)
    df["primary_genre"] = df["genre_list"].apply(lambda items: items[0] if items else "Unknown")
    df["genre_count"] = df["genre_list"].apply(len)
    df["audience_tier"] = df["rating"].map(RATING_AUDIENCE_MAP).fillna("Other")
    return df


def explode_genres(df: pd.DataFrame) -> pd.DataFrame:
    """Return one row per (title, unique genre) pair for genre-level analysis."""
    if df.empty:
        return df.assign(genre=pd.Series(dtype="object"))
    exploded = df.explode("genre_list").rename(columns={"genre_list": "genre"})
    return exploded[exploded["genre"].notna() & (exploded["genre"] != "")].copy()
