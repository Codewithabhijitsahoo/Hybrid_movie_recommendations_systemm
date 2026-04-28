import os
import pickle
import pandas as pd
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from sklearn.metrics.pairwise import cosine_similarity
from models import db, User, Rating

app = Flask(__name__)
CORS(app)

# Database Configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'flickfinder.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Ensure tables are created
with app.app_context():
    db.create_all()

# Logic from the User
TMDB_API_KEY = "9578fe9fcfa44dcafb9cd5ba675ec208"

# Load the models
movies_dict = pickle.load(open("movie_dict.pkl", "rb"))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open("similarity.pkl", "rb"))


def fetch_movie_details(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}&append_to_response=credits"
    try:
        data = requests.get(url).json()
        poster = "https://image.tmdb.org/t/p/w500" + str(data.get("poster_path", "")) if data.get("poster_path") else ""
        backdrop = "https://image.tmdb.org/t/p/original" + str(data.get("backdrop_path", "")) if data.get("backdrop_path") else ""
        overview = data.get("overview", "")
        rating = round(data.get("vote_average", 0) / 2, 1)
        year = int(data.get("release_date", "0000-00-00").split("-")[0]) if data.get("release_date") else 0
        genres = [g["name"] for g in data.get("genres", [])]
        cast = [c["name"] for c in data.get("credits", {}).get("cast", [])[:5]]
    except:
        poster = ""
        backdrop = ""
        overview = ""
        rating = 0
        year = 0
        genres = []
        cast = []
    return {
        "poster": poster,
        "backdrop": backdrop,
        "overview": overview,
        "rating": rating,
        "year": year,
        "genres": genres,
        "cast": cast
    }


# CONTENT BASED
def content_based_recommend(movie_title, n=5):
    try:
        idx = movies[movies["title"] == movie_title].index[0]
    except IndexError:
        return []

    sims = sorted(
        list(enumerate(similarity[idx])),
        key=lambda x: x[1],
        reverse=True
    )[1:n+1]

    recs = []
    for i in sims:
        row = movies.iloc[i[0]]
        mid = row.movie_id
        details = fetch_movie_details(mid)
        recs.append({
            "id": int(mid),
            "title": row.title,
            **details
        })

    return recs


# COLLABORATIVE
def collaborative_recommend(user_id, n=5):
    all_ratings = Rating.query.all()
    ratings = {}

    for r in all_ratings:
        ratings.setdefault(str(r.user_id), {})
        ratings[str(r.user_id)][r.movie_id] = r.rating

    if str(user_id) not in ratings or len(ratings[str(user_id)]) < 2:
        return []

    rating_df = pd.DataFrame(ratings).T.fillna(0)
    sim = cosine_similarity(rating_df)
    sim_df = pd.DataFrame(sim, index=rating_df.index, columns=rating_df.index)
    sim_users = sim_df[str(user_id)].drop(str(user_id))
    
    # only continue if we have sum
    if sim_users.sum() == 0:
        return []

    weighted_scores = pd.Series(0.0, index=rating_df.columns)

    for u, score in sim_users.items():
        weighted_scores += rating_df.loc[u] * score

    weighted_scores = weighted_scores / sim_users.sum()
    weighted_scores = weighted_scores[rating_df.loc[str(user_id)] == 0]
    top_movies = weighted_scores.sort_values(ascending=False).head(n).index

    recs = []
    for mid in top_movies:
        movie_data = movies[movies["movie_id"] == mid]
        if movie_data.empty:
            continue
        row = movie_data.iloc[0]
        details = fetch_movie_details(mid)
        recs.append({
            "id": int(mid),
            "title": row.title,
            **details
        })

    return recs


# --- Flask Endpoints ---

@app.route('/movies', methods=['GET'])
def get_movies():
    # Return top 12 movies to mimic the frontend mock data
    top_movies = movies.head(12)
    response = []
    for _, row in top_movies.iterrows():
        mid = row.movie_id
        details = fetch_movie_details(mid)
        response.append({
            "id": int(mid),
            "title": row.title,
            **details
        })
    return jsonify(response)


@app.route('/movies/<int:movie_id>', methods=['GET'])
def get_movie_by_id(movie_id):
    movie_data = movies[movies["movie_id"] == movie_id]
    if movie_data.empty:
        return jsonify({"error": "Not found"}), 404
        
    row = movie_data.iloc[0]
    details = fetch_movie_details(movie_id)
    return jsonify({
        "id": int(movie_id),
        "title": row.title,
        **details
    })


@app.route('/recommend', methods=['GET'])
def recommend():
    movie_id = request.args.get('movie_id', type=int)
    if not movie_id:
        return jsonify({"error": "movie_id is required"}), 400
        
    movie_data = movies[movies["movie_id"] == movie_id]
    if movie_data.empty:
        return jsonify([])
        
    movie_title = movie_data.iloc[0].title
    # The frontend mock returned 6 items, so pass n=6
    recs = content_based_recommend(movie_title, n=6)
    return jsonify(recs)


@app.route('/user_recommend', methods=['GET'])
def user_recommend_endpoint():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "user_id is required"}), 400
        
    recs = collaborative_recommend(user_id, n=8)
    
    # fallback to generic if no collaborative data
    if not recs:
        # Fallback to general popular or top movies
        top_movies = movies.head(8)
        for _, row in top_movies.iterrows():
            mid = row.movie_id
            details = fetch_movie_details(mid)
            recs.append({
                "id": int(mid),
                "title": row.title,
                **details
            })
    return jsonify(recs)


@app.route('/search', methods=['GET'])
def search_movies():
    query = request.args.get('q', '').lower()
    if not query:
        return jsonify([])
        
    filtered = movies[movies["title"].str.lower().str.contains(query, na=False)].head(10)
    recs = []
    for _, row in filtered.iterrows():
        mid = row.movie_id
        details = fetch_movie_details(mid)
        recs.append({
            "id": int(mid),
            "title": row.title,
            **details
        })
    return jsonify(recs)


@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    user = User.query.filter_by(email=email, password=password).first()
    if user:
        return jsonify({
            "id": str(user.id),
            "name": user.name,
            "email": user.email
        })
    return jsonify({"error": "Invalid credentials"}), 401


@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 400
        
    new_user = User(name=name, email=email, password=password)
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({
        "id": str(new_user.id),
        "name": new_user.name,
        "email": new_user.email
    })

@app.route('/rate', methods=['POST'])
def rate_movie():
    data = request.json
    user_id = data.get('user_id')
    movie_id = data.get('movie_id')
    rating_val = data.get('rating')
    
    if not all([user_id, movie_id, rating_val is not None]):
        return jsonify({"error": "Missing required fields"}), 400
        
    # Check if rating already exists
    rating = Rating.query.filter_by(user_id=int(user_id), movie_id=int(movie_id)).first()
    
    if rating:
        rating.rating = float(rating_val)
    else:
        rating = Rating(user_id=int(user_id), movie_id=int(movie_id), rating=float(rating_val))
        db.session.add(rating)
        
    db.session.commit()
    return jsonify({"message": "Rating saved successfully"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
