import streamlit as st
import pandas as pd
from urllib.parse import quote, unquote
from recommender import load_data, search_movies, recommend, get_all_genres, movies_by_genre, make_category

st.set_page_config(page_title="Flixora", layout="wide",initial_sidebar_state="collapsed")

movies, matrix, movie_index = load_data()

# Display all movie genres
with st.sidebar:
    st.markdown("### Genres")
    for genre in get_all_genres(movies):
        if st.button(genre, key=f"genre_{genre}", use_container_width=True):
            st.session_state.selected_genre = genre
            st.session_state.selected_movie = None


# Movie Category 

def trending_movies():
    return make_category(movies.sort_values(["vote_count", "rating"], ascending=False))

def latest_movies():
    return make_category(movies.sort_values("release_date", ascending=False))

def arabic_movies():
    df = movies[movies["language"] == "ar"]
    return make_category(df.sort_values("vote_count", ascending=False))

def genre_movies(genre):
    df = movies[movies["genres"].str.contains(genre, case=False, na=False)]
    return make_category(df.sort_values("vote_count", ascending=False))


# Session State Initialization
if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None
if "selected_genre" not in st.session_state:
    st.session_state.selected_genre = None
if "last_query" not in st.session_state:
    st.session_state.last_query = ""


# Read selected movie from URL 
clicked = st.query_params.get("movie")
if clicked:
    clicked = unquote(clicked)
    if clicked in movie_index:
        st.session_state.selected_movie = clicked
    st.query_params.clear()


st.markdown(
    """
    <style>
    
        html, body, [class*="css"] { 
            font-family: 'Helvetica Neue', Arial, sans-serif; 
        }
        
        #MainMenu, footer { 
            visibility: hidden;
        }

        header[data-testid="stHeader"] {
            background: transparent !important;
            height: 2.5rem !important;
        }

        .block-container { 
            padding-top: 1.2rem !important; 
            padding-bottom: 2rem !important; 
            max-width: 100% !important; 
        }
        .stApp { 
            background-color: #0d0d0d;
            }

        /* ---------------Header & Search Bar---------------- */

        .topbar-title { 
            color:#f2f2f2; 
            font-size:26px; 
            font-weight:800; 
            padding-top:8px; 
        }
        div[data-testid="stTextInput"] input {
            background:#1c1c1c !important;
            border:1px solid #2b2b2b !important;
            border-radius:24px !important;
            color:#eaeaea !important;
            padding:10px 18px !important;
        }
        div[data-testid="stTextInput"] input:focus {
            border: 1px solid #3a3a3a !important;
            box-shadow: none !important;
            outline: none !important;
        }
        
        
        /* ---------------Movie Rows---------------- */

        .row-title { 
            color:#f2f2f2; 
            font-size:20px; 
            font-weight:700; 
            margin:26px 0 12px 4px; 
        }
        .row-wrap {
            position:relative; 
            margin-bottom:10px; 
        }
        .scroll-row {
            display:flex; gap:14px;
            overflow-x:auto; overflow-y:visible;
            scroll-behavior:smooth;
            padding:46px 10px 56px 10px;
            margin:-46px 0 -56px 0;
            scrollbar-width:none;
        }
        .scroll-row::-webkit-scrollbar { 
            display:none; 
        }
        
        /* ---------------Movie Poster Cards---------------- */

        .poster {
            flex:0 0 auto; width:190px; height:270px;
            border-radius:10px; position:relative; overflow:hidden;
            box-shadow:0 6px 18px rgba(0,0,0,0.55);
            transition:transform .28s cubic-bezier(.25,.8,.25,1), box-shadow .28s ease;
            background-size:cover; background-position:center; text-decoration:none; display:block;
        }
        .poster:hover { 
            transform:scale(1.22); 
            z-index:40; 
            box-shadow:0 26px 46px rgba(0,0,0,0.75);
        }
        .poster-shade {
            position:absolute; inset:0;
            background:linear-gradient(to top, rgba(0,0,0,0.88) 0%, rgba(0,0,0,0.0) 55%);
        }
        .poster:hover .poster-shade {
            background:linear-gradient(to top, rgba(0,0,0,0.94) 0%, rgba(0,0,0,0.05) 65%); 
        }

        /* ---------------Movie Details Card---------------- */

        .movie-card { 
            background:#151515; 
            border-radius:22px; 
            padding:32px; 
            box-shadow:0 15px 40px rgba(0,0,0,.45); 
        }
        .movie-card h1 { 
            font-size:38px; 
            font-weight:800; 
            color:#fff; 
            margin-bottom:16px; 
        }
        .movie-info { 
            display:flex; 
            gap:24px; 
            margin-bottom:16px; 
            font-size:16px; 
            color:#FFD54F; 
        }
        .movie-genre { 
            font-size:15px; 
            color:#bfbfbf; 
            margin-bottom:18px; 
        }
        .movie-card p { 
            font-size:15px; 
            line-height:1.8; 
            color:#ececec; 
            margin-bottom:26px; 
        }
        .movie-poster img { 
            border-radius:16px;
            box-shadow:0 10px 35px rgba(0,0,0,.5); 
            width:100%; 
        }
        
        /* ---------------Sidebar---------------- */

        [data-testid="stSidebar"] {
            background-color: #0d0d0d !important;
            border-right: 1px solid #1f1f1f !important;
            width: 150px !important;
        }
        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1rem !important;
        }
        [data-testid="stSidebar"] h3 {
            color: #f2f2f2 !important;
        }
        [data-testid="stSidebar"] button {
            background-color: #1c1c1c !important;
            color: #eaeaea !important;
            border: 1px solid #2b2b2b !important;
            border-radius: 8px !important;
        }
        [data-testid="stSidebar"] button:hover {
            background-color: #2b2b2b !important;
            border-color: #E50914 !important;
            color: #ffffff !important;
        }
        
        /* ---------------Icons---------------- */

        [data-testid="stIconMaterial"] {
            color: #ffffff !important;
        }
        
        /* ---------------Main Buttons---------------- */

        [data-testid="stMain"] div[data-testid="stButton"] button {
            background-color: #1c1c1c !important;
            color: #ffffff !important;
            border: 1px solid #2b2b2b !important;
            border-radius: 8px !important;
        }

        [data-testid="stMain"] div[data-testid="stButton"] button:hover {
            background-color: #2b2b2b !important;
            border-color: #E50914 !important;
            color: #ffffff !important;
        }
    </style>
    """,unsafe_allow_html=True,)


# Clickable movie poster
def poster_card(title, poster_url):
    href = f"?movie={quote(title)}"
    return f"""
    <a class="poster" href="{href}" style="background-image:url('{poster_url}');" target="_self">
        <div class="poster-shade"></div>
    </a>
    """
    
# Display a horizontal movie row
def render_row(row_title, df):
    if df is None or df.empty:
        return
    cards = "".join(
        poster_card(row["title"], row["poster"])
        for _, row in df.iterrows()
    )
    st.markdown(
        f"""
        <div class="row-wrap">
            <div class="row-title">{row_title}</div>
            <div class="scroll-row">{cards}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# Header and Search Bar
st.markdown('<div class="topbar-title">Fli<span style="color:#E50914;">xora</span></div>', unsafe_allow_html=True)

query = st.text_input(
    "",
    placeholder="Search for movies...",
    key="search_box",
    label_visibility="collapsed"
)


# Search Movies
if query.strip():
    matches = search_movies(movies, query)[:15]

    if matches:
        if st.session_state.last_query != query:
            st.session_state.last_query = query
            st.session_state.selected_movie = matches[0]
 
            
# Display the selected movie details and recommended movies
if st.session_state.selected_movie and st.session_state.selected_movie in movie_index:
    movie = movies.iloc[movie_index[st.session_state.selected_movie]]
    year = str(movie["release_date"])[:4] if pd.notna(movie["release_date"]) else ""

    col_poster, col_info = st.columns([1, 2.3])
    with col_poster:
        st.markdown(f'<div class="movie-poster"><img src="{movie["poster"]}"></div>', unsafe_allow_html=True)
    with col_info:
        st.markdown(
            f"""
            <div class="movie-card">
                <h1>{movie['title']}</h1>
                <div class="movie-info">
                    <span>⭐ {movie['rating']}</span>
                    <span>{year}</span>
                    <span>{str(movie['language']).upper()}</span>
                </div>
                <div class="movie-genre">{movie['genres']}</div>
                <p>{movie['overview']}</p>

            </div>
            """,
            unsafe_allow_html=True,
        )

    render_row("Recommended For You", recommend(movies, matrix, movie_index, st.session_state.selected_movie))
else:
    st.markdown(
        '<p style="color:#8a8a8a; padding:0 4px;">Select any movie below to see its details and recommendations.</p>',
        unsafe_allow_html=True,
    )

# Display movie categories on the home page
if st.session_state.selected_genre:
    render_row(st.session_state.selected_genre, movies_by_genre(movies, st.session_state.selected_genre, limit=30))

    if st.button("Back to Home"):
        st.session_state.selected_genre = None
        st.rerun()
else:
    render_row("Trending", trending_movies())
    render_row("New Releases", latest_movies())
    render_row("Action", genre_movies("Action"))
    render_row("Comedy", genre_movies("Comedy"))
    render_row("Animation", genre_movies("Animation"))
    render_row("Arabic Movies", arabic_movies())