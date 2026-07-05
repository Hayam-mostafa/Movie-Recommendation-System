import os
import requests
from dotenv import load_dotenv


load_dotenv()

API_KEY = os.getenv("TMDB_API_KEY")

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

session = requests.Session()
GENRE_DICT = None


# Download movies from TMDB
def discover_movies(page=1, endpoint="discover/movie", language="en-US", **filters):
    if not API_KEY:
        return []

    genre_dict = get_genres()

    params = {
        "api_key": API_KEY,
        "language": language,
        "page": page,
        "include_adult": False,
    }
    params.update(filters)

    try:
        response = session.get(f"{BASE_URL}/{endpoint}", params=params, timeout=15)
        response.raise_for_status()
    except requests.RequestException:
        return []

    movies = []

    for movie in response.json().get("results", []):
        genres = " ".join(
            genre_dict.get(gid, "") for gid in movie.get("genre_ids", [])
        )

        poster = (
            IMAGE_BASE_URL + movie["poster_path"]
            if movie.get("poster_path")
            else None
        )

        movies.append({
            "movie_id": movie.get("id"),
            "title": movie.get("title"),
            "overview": movie.get("overview"),
            "genres": genres,
            "release_date": movie.get("release_date"),
            "year": movie.get("release_date", "")[:4],
            "rating": movie.get("vote_average"),
            "language": movie.get("original_language"),
            "poster": poster,
        })

    return movies


# Download additional data for a movie
def get_movie_details(movie_id):
    if not API_KEY:
        return {}

    params = {"api_key": API_KEY}

    try:
        movie = session.get(f"{BASE_URL}/movie/{movie_id}", params=params, timeout=15).json()
        credits = session.get(f"{BASE_URL}/movie/{movie_id}/credits", params=params, timeout=15).json()
        keywords = session.get(f"{BASE_URL}/movie/{movie_id}/keywords", params=params, timeout=15).json()
    except requests.RequestException:
        return {}

    director = ""
    for person in credits.get("crew", []):
        if person.get("job") == "Director":
            director = person.get("name", "").replace(" ", "")
            break

    cast = " ".join(
        actor.get("name", "").replace(" ", "") for actor in credits.get("cast", [])[:8]
    )

    keyword_list = " ".join(
        keyword.get("name", "").replace(" ", "") for keyword in keywords.get("keywords", [])
    )

    companies = " ".join(
        company.get("name", "").replace(" ", "") for company in movie.get("production_companies", [])
    )

    countries = " ".join(
        country.get("iso_3166_1", "") for country in movie.get("production_countries", [])
    )

    return {
        "cast": cast,
        "director": director,
        "keywords": keyword_list,
        "companies": companies,
        "countries": countries,
        "runtime": movie.get("runtime"),
        "vote_count": movie.get("vote_count"),
    }


# Load and cache movie genres
def get_genres():
    global GENRE_DICT

    if GENRE_DICT is not None:
        return GENRE_DICT

    try:
        response = session.get(
            f"{BASE_URL}/genre/movie/list",
            params={"api_key": API_KEY, "language": "en-US"},
            timeout=15,
        )
        response.raise_for_status()
    except requests.RequestException:
        return {}

    GENRE_DICT = {genre["id"]: genre["name"] for genre in response.json().get("genres", [])}
    return GENRE_DICT