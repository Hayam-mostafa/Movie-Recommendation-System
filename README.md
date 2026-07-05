# Flixora — Movie Recommendation System

Flixora is a movie recommendation system built using Python and Streamlit. It recommends similar movies based on movie content like overview, genres, cast, director, and keywords using TF-IDF and cosine similarity.

## Features

- Search for any movie by title
- Get similar movie recommendations
- Hybrid ranking using:
  - Similarity between movies
  - Movie ratings
  - Vote count
- Browse movies by genre from the sidebar
- Pre-built sections like Trending, New Releases, Action, Comedy, Animation, and Arabic Movies
- Movie details page with poster, rating, year, language, and overview
- Simple and interactive Streamlit UI
- Movie data automatically collected from the TMDB API

## How It Works
Each movie is represented as a combined text profile built from its metadata (overview, genres, cast, director, keywords, and production companies).
 
These profiles are converted into numerical vectors using TF-IDF.
 
Then, cosine similarity is applied to measure how close movies are to each other.
 
Finally, a hybrid scoring system combines content similarity, movie rating, and popularity (vote count) to improve recommendation quality.

## Tech Stack

- Python
- Streamlit
- Pandas
- Scikit-learn
- Joblib
- python-dotenv

## Project Structure

```
Movie Recommendation System/
├── app.py                     # Streamlit application
├── recommender.py             # Recommendation logic
├── requirements.txt           # Dependencies
├── .env                       # Template for the required API key
│
├── data/
│   └── movies.csv             # Processed movie dataset used to build the model
│
├── data_collection/
│   └── tmdb_api.py            # Script for collecting data from TMDB
│
└── models/
    ├── movies_df.pkl          # Processed dataset
    ├── tfidf.pkl              # TF-IDF vectorizer
    ├── tfidf_matrix.pkl       # Feature matrix
    └── movie_indices.pkl      # Movie index mapping
```

## Setup & Installation
 
1. Install dependencies
```bash
   pip install -r requirements.txt
```
 
2. Run the app
```bash
   streamlit run app.py
```

## Dataset Source

The dataset is collected from the TMDB (The Movie Database) API and contains over 10,000 movies enriched with overview, genres, cast, director, and other metadata.

