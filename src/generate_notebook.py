"""Build the Netflix Content EDA Jupyter Notebook cleanly using nbformat."""

from __future__ import annotations

from pathlib import Path
import nbformat as nbf


def make_notebook() -> nbf.NotebookNode:
    """Create a structured, colorful EDA notebook for the Netflix dataset."""
    nb = nbf.v4.new_notebook()
    cells: list[nbf.NotebookNode] = []

    cells.append(
        nbf.v4.new_markdown_cell(
            """# Netflix Content Exploratory Data Analysis (EDA)

This notebook explores **500 Netflix Movies & TV Shows** across release years, countries, languages, genres, audience ratings, IMDb scores, runtime/seasons, and streaming viewership (millions).

**Goals:**
1. Inspect dataset quality (shape, types, missing values, duplicates).
2. Understand catalog composition (**Movies vs. TV Shows** and **Content Ratings**).
3. Analyze catalog growth over time (`release_year` & `date_added`).
4. Discover top producing **Countries**, **Languages**, and **Genres**.
5. Evaluate **IMDb Scores** vs. **Views (Millions)** and spotlight top-performing titles."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """import sys
from pathlib import Path

ROOT_DIR = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

from src.data_loader import load_netflix_data, explode_genres, VIBRANT_PALETTE, RATING_ORDER

CHARTS_DIR = ROOT_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# Global dark-vibrant visual theme for portfolio-grade charts
plt.rcParams.update({
    "figure.facecolor": "#0B0F19",
    "axes.facecolor": "#121826",
    "axes.edgecolor": "#2A3447",
    "axes.labelcolor": "#E2E8F0",
    "axes.titlecolor": "#FFFFFF",
    "xtick.color": "#CBD5E1",
    "ytick.color": "#CBD5E1",
    "text.color": "#F8FAFC",
    "grid.color": "#232D42",
    "grid.linestyle": "--",
    "grid.alpha": 0.6,
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "figure.titlesize": 16,
    "figure.titleweight": "bold",
})

df = load_netflix_data(ROOT_DIR / "data" / "netflix_titles.csv")
df_genres = explode_genres(df)

print(f"Dataset Shape: {df.shape[0]} rows x {df.shape[1]} columns")
print(f"Total Missing Values: {int(df.isna().sum().sum())}")
print(f"Duplicate Show IDs: {int(df['show_id'].duplicated().sum())}")
df.head()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## 1. Statistical Overview
Let's check summary statistics for numeric features (`release_year`, `duration_value`, `imdb_score`, `views_millions`) and categorical counts."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """summary = df[["release_year", "duration_value", "imdb_score", "views_millions", "added_lag_years"]].describe().round(2)
display(summary)

print("\\nContent Type Breakdown:")
display(df["type"].value_counts().to_frame("count").assign(share_pct=lambda s: (s["count"] / len(df) * 100).round(1)))"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## 2. Content Mix & Audience Ratings
Movies make up **65.6%** of the catalog (328 titles), while TV Shows represent **34.4%** (172 titles). Mature ratings (`TV-MA`, `TV-14`) dominate Netflix's library."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """fig, axes = plt.subplots(1, 2, figsize=(15, 6), facecolor="#0B0F19")
fig.suptitle("Netflix Catalog Mix & Audience Rating Breakdown", y=0.98)

# Donut chart: Movies vs TV Shows
type_counts = df["type"].value_counts()
wedges, texts, autotexts = axes[0].pie(
    type_counts.values,
    labels=type_counts.index,
    autopct=lambda p: f"{p:.1f}%\\n({int(round(p * len(df) / 100))})",
    startangle=140,
    colors=["#E50914", "#00D4FF"],
    pctdistance=0.75,
    wedgeprops={"width": 0.45, "edgecolor": "#0B0F19", "linewidth": 3},
    textprops={"color": "#FFFFFF", "fontsize": 12, "fontweight": "bold"},
)
axes[0].set_title("Movies vs. TV Shows Share", pad=12)
axes[0].text(0, 0, f"{len(df)}\\nTotal Titles", ha="center", va="center", fontsize=13, fontweight="bold", color="#F8FAFC")

# Horizontal bar: Ratings split by type
rating_pivot = (
    df.groupby(["rating", "type"]).size().unstack(fill_value=0)
    .reindex(RATING_ORDER[::-1])
)
y_pos = np.arange(len(rating_pivot))
axes[1].barh(y_pos, rating_pivot["Movie"], color="#E50914", label="Movie", height=0.65)
axes[1].barh(y_pos, rating_pivot["TV Show"], left=rating_pivot["Movie"], color="#00D4FF", label="TV Show", height=0.65)
axes[1].set_yticks(y_pos)
axes[1].set_yticklabels(rating_pivot.index, fontweight="bold")
axes[1].set_xlabel("Number of Titles")
axes[1].set_title("Content Ratings Stacked by Type", pad=12)
axes[1].grid(axis="x", alpha=0.4)
axes[1].legend(frameon=True, facecolor="#1A2234", edgecolor="#2A3447")

totals = rating_pivot.sum(axis=1)
for idx, total in enumerate(totals):
    axes[1].text(total + 3, idx, f"{total}", va="center", fontsize=10, fontweight="bold", color="#FFB800")
axes[1].set_xlim(0, totals.max() * 1.14)

plt.tight_layout()
fig.savefig(CHARTS_DIR / "01_content_type_and_ratings.png", dpi=200, bbox_inches="tight")
plt.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## 3. Catalog Growth Over Time (Release Year vs. Date Added)
Tracking how Movies and TV Shows scale across release years (`2010–2026`)."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """yearly = df.groupby(["release_year", "type"]).size().unstack(fill_value=0).sort_index()
added_yearly = df.groupby(["added_year", "type"]).size().unstack(fill_value=0).sort_index()

fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor="#0B0F19")
fig.suptitle("Netflix Content Growth Timeline (2010–2026)", y=0.98)

# Left: Release Year stacked area
axes[0].stackplot(
    yearly.index,
    yearly["Movie"],
    yearly["TV Show"],
    labels=["Movies", "TV Shows"],
    colors=["#E50914", "#00D4FF"],
    alpha=0.82,
)
axes[0].plot(yearly.index, yearly.sum(axis=1), color="#FFB800", marker="o", linewidth=2, label="Total Titles")
axes[0].set_title("Titles by Original Release Year")
axes[0].set_xlabel("Release Year")
axes[0].set_ylabel("Number of Titles")
axes[0].grid(True, alpha=0.4)
axes[0].legend(loc="upper left", frameon=True, facecolor="#1A2234", edgecolor="#2A3447")

# Right: Added Year grouped lines + fill
axes[1].plot(added_yearly.index, added_yearly["Movie"], color="#FF5E5B", marker="o", linewidth=2.5, label="Movies Added")
axes[1].fill_between(added_yearly.index, added_yearly["Movie"], color="#FF5E5B", alpha=0.18)
axes[1].plot(added_yearly.index, added_yearly["TV Show"], color="#06D6A0", marker="s", linewidth=2.5, label="TV Shows Added")
axes[1].fill_between(added_yearly.index, added_yearly["TV Show"], color="#06D6A0", alpha=0.18)
axes[1].set_title("Titles by Year Added to Netflix")
axes[1].set_xlabel("Year Added")
axes[1].set_ylabel("Number of Titles")
axes[1].grid(True, alpha=0.4)
axes[1].legend(loc="upper left", frameon=True, facecolor="#1A2234", edgecolor="#2A3447")

plt.tight_layout()
fig.savefig(CHARTS_DIR / "02_yearly_content_growth.png", dpi=200, bbox_inches="tight")
plt.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## 4. Top Producing Countries & Languages
The United States, India, and the United Kingdom lead production volume, while Korean, Japanese, Spanish, and French titles add global diversity."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """country_stats = (
    df.groupby("country")
    .agg(titles=("show_id", "count"), avg_imdb=("imdb_score", "mean"), total_views=("views_millions", "sum"))
    .sort_values("titles", ascending=True)
)
lang_stats = (
    df.groupby("language")
    .agg(titles=("show_id", "count"), avg_imdb=("imdb_score", "mean"))
    .sort_values("titles", ascending=True)
)

fig, axes = plt.subplots(1, 2, figsize=(16, 6.5), facecolor="#0B0F19")
fig.suptitle("Global Footprint: Top Countries & Languages on Netflix", y=0.98)

colors_c = sns.color_palette("plasma", n_colors=len(country_stats))
bars_c = axes[0].barh(country_stats.index, country_stats["titles"], color=colors_c, height=0.68)
axes[0].set_title("Titles by Country (with Avg IMDb Score)")
axes[0].set_xlabel("Number of Titles")
axes[0].grid(axis="x", alpha=0.4)
for bar, (_, row) in zip(bars_c, country_stats.iterrows()):
    axes[0].text(
        bar.get_width() + 2,
        bar.get_y() + bar.get_height() / 2,
        f"{int(row['titles'])}  (★ {row['avg_imdb']:.2f})",
        va="center",
        fontsize=9.5,
        fontweight="bold",
        color="#F8FAFC",
    )
axes[0].set_xlim(0, country_stats["titles"].max() * 1.24)

colors_l = sns.color_palette("viridis", n_colors=len(lang_stats))
bars_l = axes[1].barh(lang_stats.index, lang_stats["titles"], color=colors_l, height=0.62)
axes[1].set_title("Titles by Primary Language (with Avg IMDb Score)")
axes[1].set_xlabel("Number of Titles")
axes[1].grid(axis="x", alpha=0.4)
for bar, (_, row) in zip(bars_l, lang_stats.iterrows()):
    axes[1].text(
        bar.get_width() + 3,
        bar.get_y() + bar.get_height() / 2,
        f"{int(row['titles'])}  (★ {row['avg_imdb']:.2f})",
        va="center",
        fontsize=9.5,
        fontweight="bold",
        color="#F8FAFC",
    )
axes[1].set_xlim(0, lang_stats["titles"].max() * 1.22)

plt.tight_layout()
fig.savefig(CHARTS_DIR / "03_top_countries_languages.png", dpi=200, bbox_inches="tight")
plt.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## 5. Genre Landscape: Title Volume vs. Streaming Views
After deduplicating multi-tag entries cleanly, let's compare how many titles exist in each genre against the average and total views (in millions) they earn."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """genre_stats = (
    df_genres.groupby("genre")
    .agg(
        titles=("show_id", "count"),
        avg_views=("views_millions", "mean"),
        total_views=("views_millions", "sum"),
        avg_imdb=("imdb_score", "mean"),
    )
    .sort_values("titles", ascending=True)
)

fig, axes = plt.subplots(1, 2, figsize=(16, 6.5), facecolor="#0B0F19")
fig.suptitle("Genre Popularity: Catalog Count vs. Average Views", y=0.98)

palette_g = [VIBRANT_PALETTE[i % len(VIBRANT_PALETTE)] for i in range(len(genre_stats))]
bars_g1 = axes[0].barh(genre_stats.index, genre_stats["titles"], color=palette_g, height=0.65)
axes[0].set_title("Title Count by Genre")
axes[0].set_xlabel("Number of Titles")
axes[0].grid(axis="x", alpha=0.4)
for bar in bars_g1:
    w = bar.get_width()
    axes[0].text(w + 1.5, bar.get_y() + bar.get_height() / 2, f"{int(w)}", va="center", fontweight="bold", color="#FFFFFF")
axes[0].set_xlim(0, genre_stats["titles"].max() * 1.15)

genre_by_views = genre_stats.sort_values("avg_views", ascending=True)
y_g = np.arange(len(genre_by_views))
axes[1].hlines(y=y_g, xmin=0, xmax=genre_by_views["avg_views"], color="#00D4FF", linewidth=3)
axes[1].scatter(genre_by_views["avg_views"], y_g, color="#FFB800", s=110, zorder=3, edgecolors="#FFFFFF", linewidth=1.2)
axes[1].set_yticks(y_g)
axes[1].set_yticklabels(genre_by_views.index, fontweight="bold")
axes[1].set_title("Average Views per Title by Genre (Millions)")
axes[1].set_xlabel("Avg Views (Millions)")
axes[1].grid(axis="x", alpha=0.4)
for idx, (_, row) in enumerate(genre_by_views.iterrows()):
    axes[1].text(row["avg_views"] + 0.4, idx, f"{row['avg_views']:.1f}M", va="center", fontsize=9.5, fontweight="bold", color="#06D6A0")
axes[1].set_xlim(0, genre_by_views["avg_views"].max() * 1.18)

plt.tight_layout()
fig.savefig(CHARTS_DIR / "04_genre_popularity_and_views.png", dpi=200, bbox_inches="tight")
plt.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## 6. IMDb Score Distribution & Top-Rated Titles
Let's examine how IMDb ratings are distributed across Movies and TV Shows, and highlight the top 10 critically acclaimed titles."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor="#0B0F19")
fig.suptitle("IMDb Score Analysis & Top-Rated Netflix Titles", y=0.98)

# Histogram + KDE by Type
sns.histplot(
    data=df,
    x="imdb_score",
    hue="type",
    kde=True,
    bins=22,
    palette={"Movie": "#E50914", "TV Show": "#00D4FF"},
    alpha=0.55,
    edgecolor="#0B0F19",
    ax=axes[0],
)
mean_imdb = df["imdb_score"].mean()
axes[0].axvline(mean_imdb, color="#FFB800", linestyle="--", linewidth=2, label=f"Overall Mean ({mean_imdb:.2f})")
axes[0].set_title("IMDb Score Distribution by Content Type")
axes[0].set_xlabel("IMDb Score")
axes[0].set_ylabel("Title Count")
axes[0].grid(True, alpha=0.4)
axes[0].legend(frameon=True, facecolor="#1A2234", edgecolor="#2A3447")

# Top 10 highest-rated titles
top10_rated = df.sort_values(["imdb_score", "views_millions"], ascending=[False, False]).head(10).iloc[::-1]
bar_colors = ["#00D4FF" if t == "TV Show" else "#E50914" for t in top10_rated["type"]]
bars_r = axes[1].barh(top10_rated["title"], top10_rated["imdb_score"], color=bar_colors, height=0.65)
axes[1].set_title("Top 10 Highest-Rated Titles (Red=Movie, Cyan=TV Show)")
axes[1].set_xlabel("IMDb Score")
axes[1].set_xlim(0, 10.6)
axes[1].grid(axis="x", alpha=0.4)
for bar, (_, row) in zip(bars_r, top10_rated.iterrows()):
    axes[1].text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2, f"{row['imdb_score']:.1f} ({row['country']})", va="center", fontsize=9, fontweight="bold")

plt.tight_layout()
fig.savefig(CHARTS_DIR / "05_imdb_score_analysis.png", dpi=200, bbox_inches="tight")
plt.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## 7. Popularity vs. Critical Score (Views vs. IMDb)
Does a higher IMDb rating always lead to higher viewership? Let's visualize `imdb_score` vs. `views_millions` and annotate Netflix's biggest viral hits."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """fig, ax = plt.subplots(figsize=(13, 6.5), facecolor="#0B0F19")

for content_type, color, marker in [("Movie", "#E50914", "o"), ("TV Show", "#00D4FF", "D")]:
    sub = df[df["type"] == content_type]
    ax.scatter(
        sub["imdb_score"],
        sub["views_millions"],
        s=np.clip(sub["views_millions"] * 2.2, 35, 380),
        c=color,
        alpha=0.72,
        edgecolors="#FFFFFF",
        linewidth=0.8,
        marker=marker,
        label=content_type,
    )

top_hits = df.nlargest(6, "views_millions")
offsets = [
    (16, -2),     # The Tide Files (234.0M)
    (18, 12),     # Distant Promise (150.5M)
    (18, -18),    # The Savage Tide (136.8M)
    (-145, 16),   # Fallen Mirage (118.9M)
    (-165, -18),  # Neon Signal: Origins (103.1M)
    (16, -12),    # Kingdom & Summer (91.4M)
]
for (_, row), (dx, dy) in zip(top_hits.iterrows(), offsets):
    ax.annotate(
        f"{row['title']} ({row['views_millions']:.1f}M)",
        xy=(row["imdb_score"], row["views_millions"]),
        xytext=(dx, dy),
        textcoords="offset points",
        fontsize=9.5,
        fontweight="bold",
        color="#FFB800",
        arrowprops={"arrowstyle": "->", "color": "#FFB800", "lw": 1.1},
    )

ax.axhline(df["views_millions"].median(), color="#9D4EDD", linestyle=":", linewidth=1.8, label=f"Median Views ({df['views_millions'].median():.1f}M)")
ax.axvline(df["imdb_score"].median(), color="#06D6A0", linestyle="--", linewidth=1.8, label=f"Median IMDb ({df['imdb_score'].median():.1f})")
ax.set_title("Viral Hits vs. Critical Acclaim: IMDb Score vs. Views (Millions)")
ax.set_xlabel("IMDb Score")
ax.set_ylabel("Views (Millions)")
ax.grid(True, alpha=0.4)
ax.legend(frameon=True, facecolor="#1A2234", edgecolor="#2A3447")

plt.tight_layout()
fig.savefig(CHARTS_DIR / "06_views_vs_imdb_scatter.png", dpi=200, bbox_inches="tight")
plt.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## 8. Movie Runtimes & TV Show Seasons
Movies span from 75 to 169 minutes, while TV Shows range from 1 to 8 seasons."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """movies_df = df[df["type"] == "Movie"]
shows_df = df[df["type"] == "TV Show"]

fig, axes = plt.subplots(1, 2, figsize=(15, 5.8), facecolor="#0B0F19")
fig.suptitle("Format Deep-Dive: Movie Runtimes & TV Show Seasons", y=0.98)

sns.histplot(movies_df["duration_value"], bins=18, kde=True, color="#FF5E5B", edgecolor="#0B0F19", ax=axes[0])
avg_dur = movies_df["duration_value"].mean()
axes[0].axvline(avg_dur, color="#FFB800", linestyle="--", linewidth=2.2, label=f"Mean: {avg_dur:.1f} min")
axes[0].set_title("Movie Runtime Distribution (Minutes)")
axes[0].set_xlabel("Duration (Minutes)")
axes[0].set_ylabel("Number of Movies")
axes[0].grid(True, alpha=0.4)
axes[0].legend(frameon=True, facecolor="#1A2234", edgecolor="#2A3447")

season_counts = shows_df["duration_value"].value_counts().sort_index()
season_colors = sns.color_palette("cool", n_colors=len(season_counts))
bars_s = axes[1].bar(season_counts.index.astype(str), season_counts.values, color=season_colors, width=0.6)
axes[1].set_title("TV Show Season Count Distribution")
axes[1].set_xlabel("Number of Seasons")
axes[1].set_ylabel("Number of TV Shows")
axes[1].grid(axis="y", alpha=0.4)
for bar in bars_s:
    h = bar.get_height()
    axes[1].text(bar.get_x() + bar.get_width() / 2, h + 0.5, f"{int(h)}", ha="center", fontweight="bold", color="#FFFFFF")
axes[1].set_ylim(0, season_counts.max() * 1.16)

plt.tight_layout()
fig.savefig(CHARTS_DIR / "07_duration_and_seasons.png", dpi=200, bbox_inches="tight")
plt.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## 9. Regional Genre Matrix (Country × Genre Heatmap)
Which countries specialize in which genres? This heatmap reveals content concentration across all 12 countries and 11 genres."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """heatmap_data = pd.crosstab(df_genres["country"], df_genres["genre"])
heatmap_data = heatmap_data.loc[heatmap_data.sum(axis=1).sort_values(ascending=False).index]

fig, ax = plt.subplots(figsize=(14, 7.5), facecolor="#0B0F19")
sns.heatmap(
    heatmap_data,
    annot=True,
    fmt="d",
    cmap="magma",
    linewidths=0.6,
    linecolor="#0B0F19",
    cbar_kws={"label": "Number of Titles"},
    ax=ax,
)
ax.set_title("Country × Genre Concentration Heatmap", pad=14)
ax.set_xlabel("Genre")
ax.set_ylabel("Country")
plt.xticks(rotation=30, ha="right")

plt.tight_layout()
fig.savefig(CHARTS_DIR / "08_country_genre_heatmap.png", dpi=200, bbox_inches="tight")
plt.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """## Key Takeaways
- **Catalog Split**: 65.6% Movies (328) vs. 34.4% TV Shows (172), with **TV-MA** (180) and **TV-14** (152) forming two-thirds of the library.
- **Global Leaders**: **United States** (139), **India** (70), and **United Kingdom** (63) lead in title count across 12 countries and 9 languages.
- **Standout Performers**: *The Tide Files* leads viewership at **234.0M views**, while *Project Season* achieves the highest IMDb score at **9.5**.
- **Interactive Exploration**: Run `streamlit run app.py` to explore every dimension interactively."""
        )
    )

    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.14",
        },
    }
    return nb


if __name__ == "__main__":
    out_path = Path("notebooks/netflix_eda.ipynb")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    notebook = make_notebook()
    with out_path.open("w", encoding="utf-8") as fh:
        nbf.write(notebook, fh)
    print(f"Wrote {out_path}")
