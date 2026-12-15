# 🎬 Netflix Content Visualization & Analytics Dashboard

An end-to-end **Data Science & Interactive Visualization** project analyzing **500 Netflix Movies and TV Shows** across global markets, languages, genres, audience ratings, IMDb scores, runtimes/seasons, and streaming viewership (in millions).

Built with **Python**, **Pandas**, **Plotly**, **Streamlit**, **Matplotlib**, and **Seaborn**.

DONE BY 
~ PRAJIT S T ( CIS941 )

---

## ✨ Key Features

- **Interactive Streamlit + Plotly Dashboard (`app.py`)**
  - **Live Sidebar Filters**: Filter dynamically by Content Type, Country, Language, Genre, Audience Rating, Release Year range, and IMDb Score range.
  - **5 Interactive Views**:
    1. **Overview & Trends**: Movies vs. TV Shows donut, rating breakdown, release timeline (`2010–2026`), and audience maturity tiers.
    2. **Geography & Languages**: Interactive world choropleth map, country volume vs. IMDb ranking, and Language × Format sunburst.
    3. **Genres & Popularity**: Genre treemap, Avg IMDb vs. Avg Views bubble chart, and Country × Genre concentration heatmap.
    4. **Ratings & Blockbusters**: Interactive IMDb vs. Views scatter plot, rating violin distributions, and Top 12 Most-Watched titles.
    5. **Duration & Data Explorer**: Movie runtime histogram, TV Show season distribution, full-text search, and one-click filtered CSV download.
- **Exploratory Data Analysis Notebook (`notebooks/netflix_eda.ipynb`)**: Fully executed notebook with summary statistics, narrative insights, and automated chart export.
- **High-Resolution Chart Gallery (`charts/`)**: 8 colorful, publication-ready dark-theme PNG charts.

---

## 📊 Key Dataset Insights

- **Catalog Split**: **500 titles** total — **328 Movies (65.6%)** and **172 TV Shows (34.4%)** with **0 missing values**.
- **Audience Ratings**: Mature and teen categories dominate — **TV-MA (180)** and **TV-14 (152)** account for **66.4%** of the catalog.
- **Global Footprint**: Covers **12 countries** and **9 languages**, led by the **United States (139)**, **India (70)**, and the **United Kingdom (63)**.
- **Quality & Viewership**: IMDb scores range from **3.7 to 9.5** (mean **6.66**), while views range from **0.5M to 234.0M** (mean **15.89M**).
- **Top Performers**: *The Tide Files* leads viewership at **234.0M views**, while *Project Season* holds the highest IMDb score at **9.5**.

---

## 🖼️ Visual Chart Previews

| Catalog Mix & Ratings | Growth Timeline (2010–2026) |
| :---: | :---: |
| ![Catalog Mix and Ratings](charts/01_content_type_and_ratings.png) | ![Yearly Content Growth](charts/02_yearly_content_growth.png) |

| Global Countries & Languages | Genre Popularity & Views |
| :---: | :---: |
| ![Top Countries and Languages](charts/03_top_countries_languages.png) | ![Genre Popularity](charts/04_genre_popularity_and_views.png) |

| IMDb Score Analysis | Views vs. IMDb Scatter |
| :---: | :---: |
| ![IMDb Score Analysis](charts/05_imdb_score_analysis.png) | ![Views vs IMDb Scatter](charts/06_views_vs_imdb_scatter.png) |

| Runtime & Seasons | Country × Genre Heatmap |
| :---: | :---: |
| ![Duration and Seasons](charts/07_duration_and_seasons.png) | ![Country Genre Heatmap](charts/08_country_genre_heatmap.png) |

---

## 📁 Project Structure

```text
netflix-content-dashboard/
├── app.py                        # Interactive Streamlit + Plotly dashboard
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore rules
├── .streamlit/
│   └── config.toml               # Dark-vibrant Streamlit theme
├── data/
│   └── netflix_titles.csv        # 500-title Netflix Movies & TV Shows dataset
├── notebooks/
│   └── netflix_eda.ipynb         # Executed EDA notebook
├── src/
│   ├── data_loader.py            # Shared data loading & feature engineering
│   └── generate_notebook.py      # Reproducible notebook generator script
└── charts/
    ├── 01_content_type_and_ratings.png
    ├── 02_yearly_content_growth.png
    ├── 03_top_countries_languages.png
    ├── 04_genre_popularity_and_views.png
    ├── 05_imdb_score_analysis.png
    ├── 06_views_vs_imdb_scatter.png
    ├── 07_duration_and_seasons.png
    └── 08_country_genre_heatmap.png
```

---

## 🚀 Getting Started

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/netflix-content-visualizer-.git
cd netflix-content-visualizer-

# 2. Create a virtual environment and install dependencies
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt

# 3. Launch the interactive dashboard
streamlit run app.py
```


