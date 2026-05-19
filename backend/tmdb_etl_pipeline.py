import argparse
import sys
import os
import requests
from dotenv import load_dotenv
from supabase import create_client, Client
from pinecone import Pinecone
from langchain_huggingface import HuggingFaceEmbeddings

# Load environment configuration
load_dotenv()

def fetch_tmdb_movies(tmdb_api_key):
    # Fetch movies that are currently playing in theaters
    url = f"https://api.themoviedb.org/3/movie/now_playing?api_key={tmdb_api_key}&language=en-US&page=1"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            print("Failed to fetch from TMDB")
            return []
        return response.json().get('results', [])
    except Exception as e:
        print(f"Error fetching new movies: {e}")
        return []

def get_movie_details(movie_id, tmdb_api_key):
    # Fetch detailed credits (cast, crew, genres) for the tags
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={tmdb_api_key}&append_to_response=credits"
    try:
        res = requests.get(url, timeout=10)
        if res.status_code != 200:
            return None
        data = res.json()
    except Exception as e:
        print(f"    [!] Error fetching details for {movie_id}: {e}")
        return None
    
    title = data.get('title', '')
    overview = data.get('overview', '')
    genres = " ".join([g['name'] for g in data.get('genres', [])])
    
    # Get top 3 cast members
    cast = " ".join([c['name'] for c in data.get('credits', {}).get('cast', [])[:3]])
    
    # Get the director
    crew = data.get('credits', {}).get('crew', [])
    director = " ".join([c['name'] for c in crew if c['job'] == 'Director'])
    
    # Combine everything to create the semantic tags
    tags = f"{overview} {genres} {cast} {director}"
    return title, tags

def main():
    parser = argparse.ArgumentParser(description="Automated TMDB ETL Pipeline")
    parser.add_argument("--tmdb-api-key", type=str, default=os.getenv("TMDB_API_KEY"), help="TMDB API Key")
    parser.add_argument("--pinecone-api-key", type=str, default=os.getenv("PINECONE_API_KEY"), help="Pinecone API Key")
    parser.add_argument("--supabase-api-key", type=str, default=os.getenv("SUPABASE_KEY"), help="Supabase API Key")
    args = parser.parse_args()
    
    if not args.tmdb_api_key or not args.pinecone_api_key or not args.supabase_api_key:
        print("Error: One or more API Keys are missing. Please set them in .env or pass as arguments.")
        sys.exit(1)

    INDEX_NAME = "movies-index"
    SUPABASE_URL = "https://jckukarepzqjiksscozi.supabase.co"
    MODEL_PATH = "all-MiniLM-L6-v2"

    print("Connecting to Supabase...")
    supabase: Client = create_client(SUPABASE_URL, args.supabase_api_key)
    
    print("Connecting to Pinecone...")
    pc = Pinecone(api_key=args.pinecone_api_key)
    index = pc.Index(INDEX_NAME)
    
    print("Loading AI Model...")
    model = HuggingFaceEmbeddings(
        model_name=MODEL_PATH,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

    print("\n[EXTRACT] Fetching new movies from TMDB...")
    movies = fetch_tmdb_movies(args.tmdb_api_key)
    
    if not movies:
        print("No movies found or API error.")
        sys.exit(0)
        
    print(f"Found {len(movies)} movies currently playing.")
    
    new_movies_added = 0
    for m in movies:
        tmdb_id = m['id']
        
        # Check if movie already exists in Supabase
        existing = supabase.table('movies').select('movie_id').eq('movie_id', tmdb_id).execute()
        if len(existing.data) > 0:
            print(f"Skipping '{m['title']}' - already in database.")
            continue
            
        print(f"\nProcessing new movie: {m['title']}")
        details = get_movie_details(tmdb_id, args.tmdb_api_key)
        if not details:
            continue
            
        title, tags = details
        
        # [TRANSFORM]
        print(f"  -> Generating embeddings...")
        vector_embedding = model.embed_query(tags)
        
        # [LOAD] to Supabase
        print(f"  -> Saving to Supabase...")
        movie_record = {"movie_id": tmdb_id, "title": title, "tags": tags}
        supabase.table("movies").upsert(movie_record).execute()
        
        # [LOAD] to Pinecone
        print(f"  -> Saving to Pinecone...")
        index.upsert(vectors=[(str(tmdb_id), vector_embedding, {"title": title, "tags": tags})])
        
        new_movies_added += 1

    print(f"\n[SUCCESS] Pipeline Complete! Added {new_movies_added} new movies.")

if __name__ == "__main__":
    main()
