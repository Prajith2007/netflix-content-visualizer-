"""Interactive Netflix Content Visualization Dashboard built with Streamlit & Plotly."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.data_loader import (
    RATING_ORDER,
    VIBRANT_PALETTE,
    explode_genres,
    load_netflix_data,
)

st.set_page_config(
    page_title="Netflix Content Analytics Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .main {
        background: radial-gradient(circle at top right, #1a1025 0%, #0b0f19 45%, #070a12 100%);
    }
    .hero-banner {
        background: linear-gradient(135deg, rgba(229,9,20,0.22) 0%, rgba(157,78,221,0.18) 50%, rgba(0,212,255,0.16) 100%);
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 16px;
        padding: 1.4rem 1.8rem;
        margin-bottom: 1.2rem;
    }
    .hero-title {
        font-size: 2.05rem;
        font-weight: 800;
        background: linear-gradient(90deg, #FFFFFF 0%, #FF5E5B 45%, #00D4FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .hero-subtitle {
        color: #CBD5E1;
        font-size: 0.98rem;
        margin-top: 0.35rem;
        margin-bottom: 0;
    }
    .kpi-card {
        background: rgba(20, 27, 45, 0.88);
        border-radius: 14px;
        padding: 1rem 1.1rem;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    }
    .kpi-label {
        color: #94A3B8;
        font-size: 0.80rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.25rem;
    }
    .kpi-value {
        color: #FFFFFF;
        font-size: 1.75rem;
        font-weight: 800;
        line-height: 1.15;
    }
    .kpi-delta {
        color: #06D6A0;
        font-size: 0.82rem;
        margin-top: 0.3rem;
        font-weight: 600;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #141B2D;
        border-radius: 10px 10px 0 0;
        padding: 10px 18px;
        color: #CBD5E1;
        border: 1px solid rgba(255,255,255,0.06);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #E50914 0%, #9D4EDD 100%) !important;
        color: #FFFFFF !important;
        font-weight: 700;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data
def get_data() -> pd.DataFrame:
    """Cache dataset loading for snappy dashboard interactions."""
    return load_netflix_data("data/netflix_titles.csv")


def style_fig(fig: go.Figure, title: str | None = None, height: int = 430) -> go.Figure:
    """Apply consistent dark-vibrant styling across all Plotly figures."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#FFFFFF")) if title else None,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(18, 24, 38, 0.72)",
        font=dict(color="#E2E8F0", size=12),
        margin=dict(l=30, r=25, t=55 if title else 25, b=35),
        legend=dict(
            bgcolor="rgba(20, 27, 45, 0.80)",
            bordercolor="rgba(255,255,255,0.10)",
            borderwidth=1,
        ),
        xaxis=dict(gridcolor="rgba(148,163,184,0.14)", zerolinecolor="rgba(148,163,184,0.2)"),
        yaxis=dict(gridcolor="rgba(148,163,184,0.14)", zerolinecolor="rgba(148,163,184,0.2)"),
    )
    return fig


def render_kpi_card(label: str, value: str, subtitle: str, accent_color: str) -> None:
    """Render a styled KPI card with a colored top border."""
    st.markdown(
        f"""
        <div class="kpi-card" style="border-top: 4px solid {accent_color};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-delta" style="color: {accent_color};">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def apply_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Render sidebar controls and return the filtered DataFrame."""
    st.sidebar.markdown("## 🎛️ Dashboard Filters")

    content_types = sorted(df["type"].unique().tolist())
    selected_types = st.sidebar.multiselect(
        "Content Type", options=content_types, default=content_types
    )

    all_countries = sorted(df["country"].unique().tolist())
    selected_countries = st.sidebar.multiselect(
        "Countries", options=all_countries, default=all_countries
    )

    all_languages = sorted(df["language"].unique().tolist())
    selected_languages = st.sidebar.multiselect(
        "Languages", options=all_languages, default=all_languages
    )

    all_genres = sorted(explode_genres(df)["genre"].unique().tolist())
    selected_genres = st.sidebar.multiselect(
        "Genres (matches any)", options=all_genres, default=[]
    )

    available_ratings = [r for r in RATING_ORDER if r in df["rating"].unique()]
    selected_ratings = st.sidebar.multiselect(
        "Content Rating", options=available_ratings, default=available_ratings
    )

    min_yr, max_yr = int(df["release_year"].min()), int(df["release_year"].max())
    year_range = st.sidebar.slider("Release Year Range", min_yr, max_yr, (min_yr, max_yr))

    min_imdb, max_imdb = float(df["imdb_score"].min()), float(df["imdb_score"].max())
    imdb_range = st.sidebar.slider(
        "IMDb Score Range",
        min_value=round(min_imdb, 1),
        max_value=round(max_imdb, 1),
        value=(round(min_imdb, 1), round(max_imdb, 1)),
        step=0.1,
    )

    mask = (
        df["type"].isin(selected_types)
        & df["country"].isin(selected_countries)
        & df["language"].isin(selected_languages)
        & df["rating"].isin(selected_ratings)
        & df["release_year"].between(year_range[0], year_range[1])
        & df["imdb_score"].between(imdb_range[0], imdb_range[1])
    )
    if selected_genres:
        selected_set = set(selected_genres)
        mask &= df["genre_list"].apply(lambda gs: bool(selected_set.intersection(gs)))

    filtered = df[mask].copy()
    st.sidebar.markdown("---")
    st.sidebar.info(f"Showing **{len(filtered)}** of **{len(df)}** titles")
    return filtered


def render_overview_tab(df: pd.DataFrame) -> None:
    """Render Content Mix, Ratings, and Timeline visualizations."""
    col1, col2 = st.columns([1, 1.35])

    with col1:
        type_counts = df["type"].value_counts().reset_index()
        type_counts.columns = ["type", "count"]
        fig_pie = px.pie(
            type_counts,
            names="type",
            values="count",
            hole=0.55,
            color="type",
            color_discrete_map={"Movie": "#E50914", "TV Show": "#00D4FF"},
        )
        fig_pie.update_traces(textinfo="percent+label+value", textfont_size=13)
        st.plotly_chart(style_fig(fig_pie, "Movies vs. TV Shows Distribution", 400), width="stretch")

    with col2:
        rating_df = df.groupby(["rating", "type"]).size().reset_index(name="count")
        fig_rating = px.bar(
            rating_df,
            x="rating",
            y="count",
            color="type",
            barmode="stack",
            category_orders={"rating": RATING_ORDER},
            color_discrete_map={"Movie": "#E50914", "TV Show": "#00D4FF"},
            text_auto=True,
        )
        fig_rating.update_layout(xaxis_title="Content Rating", yaxis_title="Number of Titles")
        st.plotly_chart(style_fig(fig_rating, "Ratings Breakdown by Content Type", 400), width="stretch")

    col3, col4 = st.columns([1.45, 1])
    with col3:
        yearly = df.groupby(["release_year", "type"]).size().reset_index(name="count")
        fig_year = px.area(
            yearly,
            x="release_year",
            y="count",
            color="type",
            color_discrete_map={"Movie": "#FF5E5B", "TV Show": "#00D4FF"},
            markers=True,
        )
        fig_year.update_layout(xaxis_title="Release Year", yaxis_title="Titles Released")
        st.plotly_chart(style_fig(fig_year, "Content Release Trend Over Time", 410), width="stretch")

    with col4:
        tier_df = (
            df.groupby("audience_tier")
            .agg(titles=("show_id", "count"), avg_views=("views_millions", "mean"))
            .reset_index()
        )
        fig_tier = px.bar(
            tier_df,
            x="audience_tier",
            y="titles",
            color="avg_views",
            color_continuous_scale="Turbo",
            text="titles",
        )
        fig_tier.update_traces(textposition="outside")
        fig_tier.update_layout(xaxis_title="Audience Tier", yaxis_title="Title Count")
        st.plotly_chart(style_fig(fig_tier, "Audience Maturity Tiers & Avg Views", 410), width="stretch")


def render_geography_tab(df: pd.DataFrame) -> None:
    """Render World Map, Country Bars, and Language Sunburst."""
    country_agg = (
        df.groupby("country")
        .agg(
            titles=("show_id", "count"),
            avg_imdb=("imdb_score", "mean"),
            total_views=("views_millions", "sum"),
        )
        .reset_index()
    )

    fig_map = px.choropleth(
        country_agg,
        locations="country",
        locationmode="country names",
        color="titles",
        hover_name="country",
        hover_data={"titles": True, "avg_imdb": ":.2f", "total_views": ":.1f"},
        color_continuous_scale="Plasma",
    )
    fig_map.update_geos(
        bgcolor="rgba(0,0,0,0)",
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#334155",
        landcolor="#1E293B",
        oceancolor="#0B0F19",
        showocean=True,
    )
    st.plotly_chart(style_fig(fig_map, "Global Content Production Footprint", 450), width="stretch")

    col1, col2 = st.columns(2)
    with col1:
        sorted_c = country_agg.sort_values("titles", ascending=True)
        fig_c = px.bar(
            sorted_c,
            x="titles",
            y="country",
            orientation="h",
            color="avg_imdb",
            color_continuous_scale="Viridis",
            text="titles",
            hover_data={"total_views": ":.1f", "avg_imdb": ":.2f"},
        )
        fig_c.update_traces(textposition="outside")
        fig_c.update_layout(xaxis_title="Title Count", yaxis_title="")
        st.plotly_chart(style_fig(fig_c, "Countries Ranked by Volume (Color = Avg IMDb)", 440), width="stretch")

    with col2:
        lang_df = df.groupby(["language", "type"]).size().reset_index(name="titles")
        fig_sun = px.sunburst(
            lang_df,
            path=["language", "type"],
            values="titles",
            color="language",
            color_discrete_sequence=VIBRANT_PALETTE,
        )
        fig_sun.update_traces(textinfo="label+percent parent")
        st.plotly_chart(style_fig(fig_sun, "Language & Format Hierarchy", 440), width="stretch")


def render_genres_tab(df: pd.DataFrame) -> None:
    """Render Genre Treemap, Bubble Chart, and Country x Genre Heatmap."""
    df_g = explode_genres(df)
    if df_g.empty:
        st.info("No genre data available for the current filters.")
        return

    genre_agg = (
        df_g.groupby("genre")
        .agg(
            titles=("show_id", "count"),
            avg_views=("views_millions", "mean"),
            total_views=("views_millions", "sum"),
            avg_imdb=("imdb_score", "mean"),
        )
        .reset_index()
    )

    col1, col2 = st.columns(2)
    with col1:
        fig_tree = px.treemap(
            genre_agg,
            path=["genre"],
            values="titles",
            color="avg_views",
            color_continuous_scale="Magma",
            hover_data={"avg_imdb": ":.2f", "total_views": ":.1f"},
        )
        fig_tree.update_traces(textinfo="label+value")
        st.plotly_chart(style_fig(fig_tree, "Genre Treemap (Size = Titles, Color = Avg Views)", 430), width="stretch")

    with col2:
        fig_bub = px.scatter(
            genre_agg,
            x="avg_imdb",
            y="avg_views",
            size="titles",
            color="genre",
            text="genre",
            size_max=48,
            color_discrete_sequence=VIBRANT_PALETTE,
        )
        fig_bub.update_traces(textposition="top center")
        fig_bub.update_layout(xaxis_title="Average IMDb Score", yaxis_title="Average Views (Millions)", showlegend=False)
        st.plotly_chart(style_fig(fig_bub, "Genre Performance: Avg IMDb vs. Avg Views", 430), width="stretch")

    heat = pd.crosstab(df_g["country"], df_g["genre"])
    heat = heat.loc[heat.sum(axis=1).sort_values(ascending=False).index]
    fig_heat = px.imshow(
        heat,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Turbo",
        labels=dict(x="Genre", y="Country", color="Titles"),
    )
    st.plotly_chart(style_fig(fig_heat, "Country × Genre Concentration Matrix", 470), width="stretch")


def render_ratings_tab(df: pd.DataFrame) -> None:
    """Render IMDb vs Views Scatter, Violin Distributions, and Top Lists."""
    fig_scatter = px.scatter(
        df,
        x="imdb_score",
        y="views_millions",
        color="type",
        size="views_millions",
        size_max=40,
        hover_name="title",
        hover_data={
            "country": True,
            "language": True,
            "rating": True,
            "genres": True,
            "release_year": True,
            "views_millions": ":.1f",
            "imdb_score": ":.1f",
        },
        color_discrete_map={"Movie": "#E50914", "TV Show": "#00D4FF"},
    )
    fig_scatter.add_hline(y=df["views_millions"].median(), line_dash="dot", line_color="#FFB800", annotation_text="Median Views")
    fig_scatter.add_vline(x=df["imdb_score"].median(), line_dash="dash", line_color="#06D6A0", annotation_text="Median IMDb")
    fig_scatter.update_layout(xaxis_title="IMDb Score", yaxis_title="Views (Millions)")
    st.plotly_chart(style_fig(fig_scatter, "Critical Quality vs. Streaming Popularity", 450), width="stretch")

    col1, col2 = st.columns(2)
    with col1:
        fig_vio = px.violin(
            df,
            x="rating",
            y="imdb_score",
            color="type",
            box=True,
            points="outliers",
            category_orders={"rating": RATING_ORDER},
            color_discrete_map={"Movie": "#E50914", "TV Show": "#00D4FF"},
        )
        fig_vio.update_layout(xaxis_title="Content Rating", yaxis_title="IMDb Score")
        st.plotly_chart(style_fig(fig_vio, "IMDb Score Spread Across Ratings", 420), width="stretch")

    with col2:
        top_views = df.nlargest(12, "views_millions").sort_values("views_millions", ascending=True)
        fig_top_v = px.bar(
            top_views,
            x="views_millions",
            y="title",
            orientation="h",
            color="type",
            text="views_millions",
            color_discrete_map={"Movie": "#FF5E5B", "TV Show": "#00D4FF"},
            hover_data=["country", "imdb_score", "genres"],
        )
        fig_top_v.update_traces(texttemplate="%{text:.1f}M", textposition="outside")
        fig_top_v.update_layout(xaxis_title="Views (Millions)", yaxis_title="")
        st.plotly_chart(style_fig(fig_top_v, "Top 12 Most-Watched Titles", 420), width="stretch")


def render_duration_explorer_tab(df: pd.DataFrame) -> None:
    """Render Runtime/Seasons distributions and searchable Data Explorer."""
    col1, col2 = st.columns(2)
    movies = df[df["type"] == "Movie"]
    shows = df[df["type"] == "TV Show"]

    with col1:
        if not movies.empty:
            fig_dur = px.histogram(
                movies,
                x="duration_value",
                nbins=18,
                color_discrete_sequence=["#FF5E5B"],
                marginal="box",
            )
            fig_dur.update_layout(xaxis_title="Runtime (Minutes)", yaxis_title="Number of Movies")
            st.plotly_chart(style_fig(fig_dur, "Movie Runtime Distribution", 390), width="stretch")
        else:
            st.info("No Movies match the active filters.")

    with col2:
        if not shows.empty:
            seasons = shows["duration_value"].value_counts().sort_index().reset_index()
            seasons.columns = ["seasons", "count"]
            seasons["seasons"] = seasons["seasons"].astype(str) + " Season(s)"
            fig_sea = px.bar(
                seasons,
                x="seasons",
                y="count",
                color="count",
                color_continuous_scale="Tealgrn",
                text="count",
            )
            fig_sea.update_traces(textposition="outside")
            fig_sea.update_layout(xaxis_title="Seasons", yaxis_title="Number of TV Shows")
            st.plotly_chart(style_fig(fig_sea, "TV Show Season Distribution", 390), width="stretch")
        else:
            st.info("No TV Shows match the active filters.")

    st.markdown("### 🔎 Interactive Dataset Explorer")
    query = st.text_input("Search by Title, Genre, Country, or Language", placeholder="e.g. Crimson, Anime, South Korea...")
    display_df = df.copy()
    if query.strip():
        q = query.strip().lower()
        search_cols = ["title", "genres", "country", "language", "rating"]
        match_mask = pd.Series(False, index=display_df.index)
        for col in search_cols:
            match_mask |= display_df[col].astype(str).str.lower().str.contains(q, na=False)
        display_df = display_df[match_mask]

    cols_to_show = [
        "show_id",
        "type",
        "title",
        "country",
        "language",
        "release_year",
        "rating",
        "duration",
        "genres",
        "imdb_score",
        "views_millions",
    ]
    st.dataframe(
        display_df[cols_to_show].sort_values("views_millions", ascending=False),
        width="stretch",
        hide_index=True,
        height=340,
    )

    csv_bytes = display_df[cols_to_show].to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Data as CSV",
        data=csv_bytes,
        file_name="netflix_filtered_titles.csv",
        mime="text/csv",
    )


def main() -> None:
    """Run the Streamlit Netflix Content Visualization Dashboard."""
    df = get_data()

    st.markdown(
        """
        <div class="hero-banner">
            <h1 class="hero-title">🎬 Netflix Content Analytics Dashboard</h1>
            <p class="hero-subtitle">
                Interactive exploration of Movies & TV Shows across global markets, genres, IMDb ratings, durations, and streaming viewership.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    filtered_df = apply_sidebar_filters(df)
    if filtered_df.empty:
        st.warning("No titles match your selected filters. Try widening your sidebar selections.")
        st.stop()

    movies_count = int((filtered_df["type"] == "Movie").sum())
    shows_count = int((filtered_df["type"] == "TV Show").sum())
    total_views_m = float(filtered_df["views_millions"].sum())
    avg_imdb = float(filtered_df["imdb_score"].mean())
    top_country = filtered_df["country"].value_counts().idxmax()
    top_country_cnt = int(filtered_df["country"].value_counts().iloc[0])
    avg_movie_min = filtered_df.loc[filtered_df["type"] == "Movie", "duration_value"].mean()
    avg_movie_str = f"{avg_movie_min:.0f} min" if pd.notna(avg_movie_min) else "N/A"

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_kpi_card("Total Titles", f"{len(filtered_df):,}", f"{movies_count} Movies · {shows_count} Shows", "#E50914")
    with k2:
        render_kpi_card("Total Views", f"{total_views_m:,.1f}M", f"Avg {filtered_df['views_millions'].mean():.1f}M / title", "#00D4FF")
    with k3:
        render_kpi_card("Average IMDb", f"★ {avg_imdb:.2f}", f"Peak: {filtered_df['imdb_score'].max():.1f} / 10", "#FFB800")
    with k4:
        render_kpi_card("Top Producer", top_country, f"{top_country_cnt} titles produced", "#9D4EDD")
    with k5:
        render_kpi_card("Avg Movie Length", avg_movie_str, f"{filtered_df['language'].nunique()} languages active", "#06D6A0")

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "📊 Overview & Trends",
            "🌍 Geography & Languages",
            "🎭 Genres & Popularity",
            "⭐ Ratings & Blockbusters",
            "⏱️ Duration & Explorer",
        ]
    )

    with tab1:
        render_overview_tab(filtered_df)
    with tab2:
        render_geography_tab(filtered_df)
    with tab3:
        render_genres_tab(filtered_df)
    with tab4:
        render_ratings_tab(filtered_df)
    with tab5:
        render_duration_explorer_tab(filtered_df)


if __name__ == "__main__":
    main()
