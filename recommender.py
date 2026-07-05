import pandas as pd
import joblib
import streamlit as st
from sklearn.metrics.pairwise import cosine_similarity

# Load data
@st.cache_resource
def load_data():
    movies = pd.read_pickle("models/movies_df.pkl")
    matrix = joblib.load("models/tfidf_matrix.pkl")
    movie_index = joblib.load("models/movie_indices.pkl")
    return movies, matrix, movie_index


# Search for movie titles matching the given text
@st.cache_data(show_spinner=False)
def search_movies(movies, text, limit=20):
    text = (text or "").strip().lower()

    if not text:
        return []

    titles = movies["title"]
    # titles that start with the search text
    mask = titles.str.lower().str.startswith(text)
    starts = movies[mask]
    # search anywhere in the title if no found
    if starts.empty:
        mask = titles.str.lower().str.contains(text, na=False)
        starts = movies[mask]

    starts = starts.sort_values("vote_count", ascending=False)

    return starts["title"].drop_duplicates().head(limit).tolist()


# Recommend similar movies based on content similarity
def recommend(movies, matrix, movie_index, movie_name, top_n=10):
    if movie_name not in movie_index:
        return pd.DataFrame()

    idx = movie_index[movie_name]
    scores = cosine_similarity(matrix[idx], matrix).flatten()
    scores = list(enumerate(scores))
    scores = sorted(scores, key=lambda x: x[1], reverse=True)[1:top_n + 1]

    data = []
    for movie_idx, sim in scores:
        movie = movies.iloc[movie_idx]
        hybrid = (
            sim * 0.70
            + (movie["rating"] / 10) * 0.20
            + min(movie["vote_count"], 5000) / 5000 * 0.10
        )
        year = ""
        if pd.notna(movie["release_date"]):
            year = str(movie["release_date"])[:4]

        data.append({
            "title": movie["title"],
            "poster": movie["poster"],
            "overview": movie["overview"],
            "genres": movie["genres"],
            "language": movie["language"],
            "rating": movie["rating"],
            "year": year,
            "hybrid": round(hybrid, 3),
        })

    df = pd.DataFrame(data)
    df = df.sort_values("hybrid", ascending=False)
    return df.reset_index(drop=True)


# Collect every unique genre found across all movies
def get_all_genres(movies):
    all_genres = set()
    for genres_str in movies["genres"].dropna():
        for g in genres_str.split():
            all_genres.add(g)
    return sorted(all_genres)
 
 
# Keep only movies that have a poster
def make_category(df, limit=18):
    df = df[df["poster"].notna()]
    return df.head(limit)


# Get movies by a specific genre
def movies_by_genre(movies, genre_name, limit=18):
    df = movies[movies["genres"].str.contains(genre_name, case=False, na=False)]
    df = make_category(df, limit)
    return df.sort_values("vote_count", ascending=False)