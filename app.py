import streamlit as st
import pandas as pd
import pickle
import requests

from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("TMDB_API_KEY")

movies_dict = pickle.load(open('movies.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity.pkl', 'rb'))

st.set_page_config(
    page_title="Movie Recommender",
    layout="wide"
)

st.markdown("""
<style>

.stApp {
    background-color: #2f4f4f;
}

.block-container {
    padding-top: 1rem;
}

header {
    visibility: hidden;
}

[data-testid="stToolbar"] {
    display: none;
}

[data-testid="stDecoration"] {
    display: none;
}

</style>
""", unsafe_allow_html=True)


def fetch_movie_details(movie_id):

    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"

    response = requests.get(url)

    data = response.json()

    poster_path = data.get("poster_path")

    if poster_path:
        poster_url = "https://image.tmdb.org/t/p/w500" + poster_path
    else:
        poster_url = None

    genres = ", ".join(
        [genre["name"] for genre in data.get("genres", [])]
    )

    return {
        "poster": poster_url,
        "rating": data.get("vote_average", "N/A"),
        "year": data.get("release_date", "N/A")[:4],
        "genres": genres,
        "overview": data.get("overview", "Not Available")
    }


def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    distances = similarity[movie_index]

    movies_list = sorted(
        enumerate(distances),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_details = []

    for i in movies_list:

        movie_id = movies.iloc[i[0]].movie_id

        movie_title = movies.iloc[i[0]].title

        recommended_movies.append(movie_title)

        recommended_details.append(
            fetch_movie_details(movie_id)
        )

    return recommended_movies, recommended_details


st.markdown(
    """
    <h1 style='text-align:center;'>
        Movie Recommendation System
    </h1>
    """,
    unsafe_allow_html=True
)

left, center, right = st.columns([1, 2, 1])

with center:

    selected_movie = st.selectbox(
        "Select a Movie",
        movies['title'].values
    )

    recommend_button = st.button(
        "Recommend",
        use_container_width=True
    )

if recommend_button:

    with st.spinner("Finding recommendations..."):

        names, details_list = recommend(selected_movie)

    cols = st.columns(5)

    for i in range(5):

        with cols[i]:

            details = details_list[i]

            if details["poster"]:
                st.image(details["poster"])

            st.markdown(
                f"<center><b>{names[i]}</b></center>",
                unsafe_allow_html=True
            )

            st.caption(f"Rating: {details['rating']}")

            st.caption(f"Year: {details['year']}")

            st.caption(f"{details['genres']}")

            with st.expander("Overview"):
                st.write(details["overview"])