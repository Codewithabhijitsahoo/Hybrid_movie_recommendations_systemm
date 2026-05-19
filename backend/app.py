import os
from dotenv import load_dotenv

# Load local environment configuration
load_dotenv()

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
import torch
import requests
import pandas as pd
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from flask_cors import CORS
from sklearn.metrics.pairwise import cosine_similarity
from rapidfuzz import process, fuzz
from supabase import create_client, Client
from pinecone import Pinecone
from embeddings import get_embedding_model

app = Flask(__name__)
CORS(app)

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://jckukarepzqjiksscozi.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
if not SUPABASE_KEY:
    raise ValueError("SUPABASE_KEY environment variable is missing! Please set it in .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Pinecone Configuration
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
if not PINECONE_API_KEY:
    raise ValueError("PINECONE_API_KEY environment variable is missing! Please set it in .env")

pc = Pinecone(api_key=PINECONE_API_KEY)
pinecone_index = pc.Index("movies-index")

model = get_embedding_model()

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
if not TMDB_API_KEY:
    raise ValueError("TMDB_API_KEY environment variable is missing! Please set it in .env")

# Pre-load movie titles for fast fuzzy matching
movie_titles_cache = {}

def ensure_title_cache():
    global movie_titles_cache
    if not movie_titles_cache:
        try:
            res = supabase.table("movies").select("movie_id, title").execute()
            for item in res.data:
                movie_titles_cache[item["movie_id"]] = item["title"]
            print(f"Loaded {len(movie_titles_cache)} movies into title cache.")
        except Exception as e:
            print(f"Error loading movie titles cache: {e}")

# Initial load attempt
ensure_title_cache()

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
        poster, backdrop, overview, rating, year, genres, cast = "", "", "", 0, 0, [], []
        
    return {
        "poster": poster,
        "backdrop": backdrop,
        "overview": overview,
        "rating": rating,
        "year": year,
        "genres": genres,
        "cast": cast
    }

# --- Recommendation Logic ---

def vector_recommend(movie_id, n=6):
    try:
        # Query Pinecone by ID to find similar movies
        response = pinecone_index.query(
            id=str(movie_id),
            top_k=n + 1,
            include_metadata=True
        )
        
        recs = []
        for match in response.matches:
            # Skip the input movie itself
            if match.id == str(movie_id):
                continue
                
            mid = int(match.id)
            title = match.metadata.get("title", "Unknown")
            details = fetch_movie_details(mid)
            recs.append({
                "id": mid,
                "title": title,
                **details
            })
        return recs[:n]
    except Exception as e:
        print(f"Pinecone recommendation error: {e}")
        return []

def collaborative_recommend(user_id, n=8):
    try:
        response = supabase.table("ratings").select("*").execute()
        all_ratings = response.data
        if not all_ratings:
            return []

        ratings_dict = {}
        for r in all_ratings:
            u_id = str(r["user_id"])
            m_id = int(r["movie_id"])
            ratings_dict.setdefault(u_id, {})[m_id] = r["rating"]

        if str(user_id) not in ratings_dict or len(ratings_dict[str(user_id)]) < 2:
            return []

        rating_df = pd.DataFrame(ratings_dict).T.fillna(0)
        sim = cosine_similarity(rating_df)
        sim_df = pd.DataFrame(sim, index=rating_df.index, columns=rating_df.index)
        
        sim_users = sim_df[str(user_id)].drop(str(user_id))
        if sim_users.sum() == 0:
            return []

        weighted_scores = pd.Series(0.0, index=rating_df.columns)
        for u, score in sim_users.items():
            weighted_scores += rating_df.loc[u] * score

        weighted_scores = weighted_scores / sim_users.sum()
        weighted_scores = weighted_scores[rating_df.loc[str(user_id)] == 0]
        top_movie_ids = weighted_scores.sort_values(ascending=False).head(n).index

        recs = []
        for mid in top_movie_ids:
            # Fetch title from Supabase
            m_res = supabase.table("movies").select("title").eq("movie_id", int(mid)).execute()
            title = m_res.data[0]["title"] if m_res.data else "Unknown"
            details = fetch_movie_details(mid)
            recs.append({
                "id": int(mid),
                "title": title,
                **details
            })
        return recs
    except Exception as e:
        print(f"Collaborative recommendation error: {e}")
        return []

def get_collaborative_scores(user_id):
    try:
        response = supabase.table("ratings").select("*").execute()
        all_ratings = response.data
        if not all_ratings:
            return pd.Series(dtype=float)

        ratings_dict = {}
        for r in all_ratings:
            u_id = str(r["user_id"])
            m_id = int(r["movie_id"])
            ratings_dict.setdefault(u_id, {})[m_id] = r["rating"]

        if str(user_id) not in ratings_dict:
            return pd.Series(dtype=float)

        rating_df = pd.DataFrame(ratings_dict).T.fillna(0)
        sim = cosine_similarity(rating_df)
        sim_df = pd.DataFrame(sim, index=rating_df.index, columns=rating_df.index)
        
        sim_users = sim_df[str(user_id)].drop(str(user_id))
        if sim_users.sum() == 0:
            return pd.Series(dtype=float)

        weighted_scores = pd.Series(0.0, index=rating_df.columns)
        for u, score in sim_users.items():
            weighted_scores += rating_df.loc[u] * score

        return weighted_scores / sim_users.sum()
    except Exception as e:
        print(f"Collab score error: {e}")
        return pd.Series(dtype=float)

# --- API Endpoints ---

@app.route('/movies', methods=['GET'])
def get_movies():
    try:
        res = supabase.table("movies").select("movie_id, title").limit(12).execute()
        response = []
        for item in res.data:
            mid = item["movie_id"]
            details = fetch_movie_details(mid)
            response.append({
                "id": mid,
                "title": item["title"],
                **details
            })
        return jsonify(response)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/movies/<int:movie_id>', methods=['GET'])
def get_movie_by_id(movie_id):
    try:
        res = supabase.table("movies").select("title").eq("movie_id", movie_id).execute()
        if not res.data:
            return jsonify({"error": "Movie not found"}), 404
        
        details = fetch_movie_details(movie_id)
        return jsonify({
            "id": movie_id,
            "title": res.data[0]["title"],
            **details
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/recommend', methods=['GET'])
def recommend():
    movie_id = request.args.get('movie_id', type=int)
    if not movie_id:
        return jsonify({"error": "movie_id is required"}), 400
    
    recs = vector_recommend(movie_id, n=6)
    return jsonify(recs)

@app.route('/user_recommend', methods=['GET'])
def user_recommend_endpoint():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "user_id is required"}), 400
        
    try:
        # Check how many likes/ratings the user has
        likes_res = supabase.table("user_likes").select("movie_id").eq("user_id", user_id).execute()
        ratings_res = supabase.table("ratings").select("movie_id").eq("user_id", user_id).execute()
        
        interacted_movies = set([item["movie_id"] for item in likes_res.data] + [item["movie_id"] for item in ratings_res.data])
        num_interactions = len(interacted_movies)
        
        recs = []
        
        # 1. Collaborative Filtering (User has enough history)
        if num_interactions >= 3:
            recs = collaborative_recommend(user_id, n=8)
            
        # 2. Content-Based using a recent interaction (User has 1-2 interactions, or Collab failed)
        if not recs and num_interactions > 0:
            movie_id = list(interacted_movies)[-1]
            recs = vector_recommend(movie_id, n=8)
            
        # 3. Content-Based using User Preferences (Cold Start / 0 interactions)
        if not recs:
            prefs_res = supabase.table("user_preferences").select("favorite_genres").eq("user_id", user_id).execute()
            if prefs_res.data and prefs_res.data[0].get("favorite_genres"):
                genres = prefs_res.data[0]["favorite_genres"]
                query = " ".join(genres)
                query_vector = model.embed_query(query)
                response = pinecone_index.query(
                    vector=query_vector,
                    top_k=8,
                    include_metadata=True
                )
                for match in response.matches:
                    m_id = int(match.id)
                    m_details = fetch_movie_details(m_id)
                    recs.append({
                        "id": m_id,
                        "title": match.metadata.get("title", "Unknown"),
                        "match_type": "semantic_preferences",
                        **m_details
                    })
                    
        # 4. Fallback to Popular Movies if STILL no recs
        if not recs:
            res = supabase.table("movies").select("movie_id, title").limit(8).execute()
            for item in res.data:
                mid = item["movie_id"]
                details = fetch_movie_details(mid)
                recs.append({
                    "id": mid,
                    "title": item["title"],
                    "match_type": "popular_fallback",
                    **details
                })
                
        return jsonify(recs)
        
    except Exception as e:
        print(f"User recommend error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/autocomplete', methods=['GET'])
def autocomplete():
    query = request.args.get('q', '')
    if len(query) < 2:
        return jsonify([])
        
    ensure_title_cache()
    try:
        results = []
        query_lower = query.lower()
        
        # 1. First priority: Movies that START with the query
        for mid, title in movie_titles_cache.items():
            if title.lower().startswith(query_lower):
                results.append({"id": mid, "title": title})
                if len(results) >= 5:
                    return jsonify(results)
                    
        # 2. Second priority: Movies that CONTAIN the query
        for mid, title in movie_titles_cache.items():
            if query_lower in title.lower() and not title.lower().startswith(query_lower):
                results.append({"id": mid, "title": title})
                if len(results) >= 5:
                    break
                    
        return jsonify(results)
    except Exception as e:
        print(f"Autocomplete error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/search', methods=['GET'])
def search_movies():
    query = request.args.get('q', '')
    user_id = request.args.get('user_id')
    if not query:
        return jsonify([])
    
    ensure_title_cache()
    try:
        # 1. Try Title Search via RapidFuzz (Hashmap/Dictionary lookup)
        best_match = None
        if movie_titles_cache:
            match_result = process.extractOne(query, movie_titles_cache, scorer=fuzz.WRatio)
            if match_result and match_result[1] >= 85:  # 85% confidence threshold
                best_match = {"movie_id": match_result[2], "title": match_result[0]}
        
        if best_match:
            # CASE A: A movie with this title exists!
            mid = best_match["movie_id"]
            print(f"Title match found: {best_match['title']}. Fetching similar movies...")
            
            # Query Pinecone by ID to find similar movies
            sim_res = pinecone_index.query(
                id=str(mid),
                top_k=10,
                include_metadata=True
            )
            
            recs = []
            details = fetch_movie_details(mid)
            recs.append({
                "id": mid,
                "title": best_match["title"],
                "match_type": "exact_title",
                **details
            })
            
            for match in sim_res.matches:
                if match.id == str(mid):
                    continue
                m_id = int(match.id)
                m_details = fetch_movie_details(m_id)
                recs.append({
                    "id": m_id,
                    "title": match.metadata.get("title", "Unknown"),
                    "match_type": "similarity",
                    **m_details
                })
        else:
            # CASE B: No title match found. Use Embeddings (Semantic Search)
            print(f"No title match for '{query}'. Performing semantic search...")
            query_vector = model.embed_query(query)
            response = pinecone_index.query(
                vector=query_vector,
                top_k=10,
                include_metadata=True
            )
            
            recs = []
            for match in response.matches:
                m_id = int(match.id)
                m_details = fetch_movie_details(m_id)
                recs.append({
                    "id": m_id,
                    "title": match.metadata.get("title", "Unknown"),
                    "match_type": "semantic_concept",
                    "score": match.score,
                    **m_details
                })
                
        # 2. Re-rank based on user type (New vs Existing)
        if user_id and recs:
            likes_res = supabase.table("user_likes").select("movie_id").eq("user_id", user_id).execute()
            ratings_res = supabase.table("ratings").select("movie_id").eq("user_id", user_id).execute()
            num_interactions = len(set([item["movie_id"] for item in likes_res.data] + [item["movie_id"] for item in ratings_res.data]))
            
            if num_interactions >= 3:
                # Existing User: Collaborative Filtering re-ranking
                collab_scores = get_collaborative_scores(user_id)
                for rec in recs:
                    mid = rec["id"]
                    rec["collab_score"] = float(collab_scores.loc[mid]) if mid in collab_scores.index else 0.0
                # Sort by collab score (leaving the exact title match at top usually)
                exact_matches = [r for r in recs if r.get("match_type") == "exact_title"]
                others = [r for r in recs if r.get("match_type") != "exact_title"]
                others = sorted(others, key=lambda x: x.get("collab_score", 0), reverse=True)
                recs = exact_matches + others
            else:
                # New User: Content-Based Filtering
                # Since Pinecone results are already sorted by vector similarity (content-based),
                # we don't need to drastically re-sort them. They are already optimized for Content.
                pass

        return jsonify(recs)

    except Exception as e:
        print(f"Search error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    try:
        res = supabase.auth.sign_in_with_password({"email": email, "password": password})
        user = res.user
        
        # Update last_login in profiles table
        supabase.table("profiles").update({
            "last_login": datetime.now(timezone.utc).isoformat()
        }).eq("id", str(user.id)).execute()
        
        return jsonify({
            "id": str(user.id),
            "name": user.user_metadata.get("name", ""),
            "email": user.email
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 401

@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    
    try:
        res = supabase.auth.sign_up({
            "email": email,
            "password": password,
            "options": {"data": {"name": name}}
        })
        user = res.user
        
        # Store user details in profiles table
        try:
            supabase.table("profiles").insert({
                "id": str(user.id),
                "email": user.email,
                "name": name,
                "last_login": datetime.now(timezone.utc).isoformat()
            }).execute()
        except Exception as e:
            print(f"Failed to insert into profiles: {e}")
            
        return jsonify({
            "id": str(user.id),
            "name": user.user_metadata.get("name", ""),
            "email": user.email
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/rate', methods=['POST'])
def rate_movie():
    data = request.json
    user_id = data.get('user_id')
    movie_id = data.get('movie_id')
    rating_val = data.get('rating')
    
    if not all([user_id, movie_id, rating_val is not None]):
        return jsonify({"error": "Missing required fields"}), 400
        
    try:
        res = supabase.table("ratings").select("*").eq("user_id", user_id).eq("movie_id", movie_id).execute()
        if res.data:
            supabase.table("ratings").update({"rating": float(rating_val)}).eq("user_id", user_id).eq("movie_id", movie_id).execute()
        else:
            supabase.table("ratings").insert({"user_id": user_id, "movie_id": int(movie_id), "rating": float(rating_val)}).execute()
        return jsonify({"message": "Rating saved successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
