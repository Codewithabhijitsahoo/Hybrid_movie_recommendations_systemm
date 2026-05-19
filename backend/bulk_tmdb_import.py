import argparse
import sys
import requests
import time
import os
from dotenv import load_dotenv
from supabase import create_client, Client
from pinecone import Pinecone
from langchain_huggingface import HuggingFaceEmbeddings

# Load environment configuration
load_dotenv()

def fetch_popular_movies(tmdb_api_key, page=1):
    url = f"https://api.themoviedb.org/3/movie/popular?api_key={tmdb_api_key}&language=en-US&page={page}"
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.json().get('results', [])
        except Exception as e:
            print(f"    [!] Error fetching page {page} (attempt {attempt+1}): {e}")
            time.sleep(2)
    return []

def get_movie_details(movie_id, tmdb_api_key):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={tmdb_api_key}&append_to_response=credits"
    for attempt in range(3):
        try:
            res = requests.get(url, timeout=10)
            if res.status_code == 200:
                data = res.json()
                title = data.get('title', '')
                overview = data.get('overview', '')
                genres = " ".join([g['name'] for g in data.get('genres', [])])
                
                cast = " ".join([c['name'] for c in data.get('credits', {}).get('cast', [])[:3]])
                crew = data.get('credits', {}).get('crew', [])
                director = " ".join([c['name'] for c in crew if c['job'] == 'Director'])
                
                tags = f"{overview} {genres} {cast} {director}"
                return title, tags
        except Exception as e:
            print(f"    [!] Error fetching details for {movie_id} (attempt {attempt+1}): {e}")
            time.sleep(2)
    return None

def main():
    parser = argparse.ArgumentParser(description="Bulk TMDB ETL Pipeline")
    parser.add_argument("--tmdb-api-key", type=str, default=os.getenv("TMDB_API_KEY"), help="TMDB API Key")
    parser.add_argument("--pinecone-api-key", type=str, default=os.getenv("PINECONE_API_KEY"), help="Pinecone API Key")
    parser.add_argument("--supabase-api-key", type=str, default=os.getenv("SUPABASE_KEY"), help="Supabase API Key")
    parser.add_argument("--target-total", type=int, default=10000, help="Target total movies in database")
    args = parser.parse_args()
    
    if not args.tmdb_api_key or not args.pinecone_api_key or not args.supabase_api_key:
        print("Error: One or more API Keys are missing. Please set them in .env or pass as arguments.")
        sys.exit(1)

    INDEX_NAME = "movies-index"
    SUPABASE_URL = "https://jckukarepzqjiksscozi.supabase.co"
    MODEL_PATH = r"D:\huggingface_models\hub\models--sentence-transformers--all-MiniLM-L6-v2\snapshots\c9745ed1d9f207416be6d2e6f8de32d1f16199bf"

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

    print("Fetching existing movie IDs to prevent duplicates...")
    existing_ids = set()
    offset = 0
    while True:
        res = supabase.table('movies').select('movie_id').range(offset, offset + 999).execute()
        if not res.data:
            break
        for row in res.data:
            existing_ids.add(row['movie_id'])
        offset += 1000
        
    current_count = len(existing_ids)
    print(f"Loaded {current_count} existing movies from Supabase.")
    
    if current_count >= args.target_total:
        print(f"You already have {current_count} movies. No need to add more to reach {args.target_total}!")
        return
        
    movies_needed = args.target_total - current_count
    print(f"\n[INFO] Need to fetch {movies_needed} more to reach {args.target_total}.\n")

    page = 1
    new_movies_added = 0

    while new_movies_added < movies_needed:
        print(f"\n--- Fetching Page {page} of Popular Movies ---")
        movies = fetch_popular_movies(args.tmdb_api_key, page=page)
        
        if not movies:
            print(f"Failed to fetch movies for page {page}. Skipping to next page...")
            page += 1
            if page > 500:
                print("Reached maximum TMDB pages (500).")
                break
            continue
            
        for m in movies:
            if new_movies_added >= movies_needed:
                break
                
            tmdb_id = m['id']
            
            # Check if movie already exists locally (O(1) time complexity)
            if tmdb_id in existing_ids:
                print(f"Skipping '{m['title']}' - already in database.")
                continue
                
            print(f"Processing new movie ({new_movies_added+1}/{movies_needed}): {m['title']}")
            details = get_movie_details(tmdb_id, args.tmdb_api_key)
            if not details:
                continue
                
            title, tags = details
            
            try:
                # 1. Generate Embeddings
                vector_embedding = model.embed_query(tags)
                
                # 2. Save to Supabase
                movie_record = {"movie_id": tmdb_id, "title": title, "tags": tags}
                supabase.table("movies").upsert(movie_record).execute()
                
                # 3. Save to Pinecone
                index.upsert(vectors=[(str(tmdb_id), vector_embedding, {"title": title, "tags": tags})])
                
                # Add to local cache so we don't duplicate
                existing_ids.add(tmdb_id)
                new_movies_added += 1
            except Exception as e:
                print(f"    [!] Error saving {title}: {e}")
                
        page += 1

    print(f"\n[SUCCESS] Bulk Import Complete! Added {new_movies_added} new movies. You now have {len(existing_ids)} total movies.")

if __name__ == "__main__":
    main()
