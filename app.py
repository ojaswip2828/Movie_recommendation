import streamlit as st
import pickle
import pandas as pd
import requests

API_KEY = "8265bd1679663a7ea12ac168da84d2e8"  # your TMDB API key

# ==============================
# Fetch poster by TMDB ID
# ==============================
def fetch_poster(movie_id, movie_name=None):
    try:
        if pd.notna(movie_id):
            url = f"https://api.themoviedb.org/3/movie/{int(movie_id)}?api_key={API_KEY}&language=en-US"
            data = requests.get(url).json()
            poster_path = data.get('poster_path')
            if poster_path:
                return "https://image.tmdb.org/t/p/w500" + poster_path

        # fallback → search by movie name
        if movie_name:
            search_url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={movie_name}"
            search_data = requests.get(search_url).json()
            if search_data.get("results"):
                poster_path = search_data["results"][0].get("poster_path")
                if poster_path:
                    return "https://image.tmdb.org/t/p/w500" + poster_path
    except:
        pass

    return "https://via.placeholder.com/500x750?text=No+Image"

# ==============================
# Recommendation function
# ==============================
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_posters = []

    for i in movies_list:
        # Normalize movie_id
        if "tmdb_id" in movies.columns:
            movie_id = movies.iloc[i[0]]["tmdb_id"]
        elif "movie_id" in movies.columns:
            movie_id = movies.iloc[i[0]]["movie_id"]
        elif "movieId" in movies.columns:
            movie_id = movies.iloc[i[0]]["movieId"]
        elif "id" in movies.columns:
            movie_id = movies.iloc[i[0]]["id"]
        else:
            movie_id = None  # fallback to search by name

        title = movies.iloc[i[0]]["title"]
        recommended_movies.append(title)
        recommended_posters.append(fetch_poster(movie_id, title))

    return recommended_movies, recommended_posters

# ==============================
# Load data
# ==============================
movies_dict = pickle.load(open("movies.pkl", "rb"))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open("similarity.pkl", "rb"))

# Debug info
st.write("✅ Columns in movies DataFrame:", movies.columns.tolist())
st.write("📌 Sample data:", movies.head())

# ==============================
# Streamlit UI
# ==============================
st.title("🎬 Movie Recommender System")

selected_movie = st.selectbox("Choose a movie you like:", movies["title"].values)

if st.button("Recommend"):
    names, posters = recommend(selected_movie)
    cols = st.columns(5)
    for idx, col in enumerate(cols):
        with col:
            st.text(names[idx])
            st.image(posters[idx])
