import argparse
import sys
from supabase import create_client, Client
from pinecone import Pinecone
from langchain_huggingface import HuggingFaceEmbeddings

def main():
    # Setup argument parser
    parser = argparse.ArgumentParser(description="ETL Pipeline to add a new movie to Supabase & Pinecone")
    parser.add_argument("--pinecone-api-key", type=str, required=True, help="Pinecone API Key")
    parser.add_argument("--supabase-api-key", type=str, required=True, help="Supabase API Key")
    args = parser.parse_args()

    # --- Configuration ---
    INDEX_NAME = "movies-index"
    SUPABASE_URL = "https://jckukarepzqjiksscozi.supabase.co"
    MODEL_PATH = r"D:\huggingface_models\hub\models--sentence-transformers--all-MiniLM-L6-v2\snapshots\c9745ed1d9f207416be6d2e6f8de32d1f16199bf"

    print("\n--- 🎬 Movie ETL Pipeline ---")
    
    # 1. EXTRACT (Get data from user input)
    print("\n[EXTRACT Phase]")
    try:
        movie_id = int(input("Enter a unique Movie ID (e.g., 99999): "))
    except ValueError:
        print("Invalid ID. Must be an integer.")
        sys.exit(1)
        
    title = input("Enter Movie Title: ").strip()
    tags = input("Enter Movie Tags (Overview, Cast, Genres combined): ").strip()
    
    if not title or not tags:
        print("Title and Tags cannot be empty!")
        sys.exit(1)

    # 2. TRANSFORM (Generate AI Embeddings)
    print("\n[TRANSFORM Phase]")
    print("Loading AI Model...")
    model = HuggingFaceEmbeddings(
        model_name=MODEL_PATH,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    
    print("Generating Vector Embedding for the movie tags...")
    vector_embedding = model.embed_query(tags)

    # 3. LOAD (Upload to Supabase and Pinecone)
    print("\n[LOAD Phase]")
    
    # Load to Supabase
    print("Connecting to Supabase...")
    supabase: Client = create_client(SUPABASE_URL, args.supabase_api_key)
    
    movie_record = {
        "movie_id": movie_id,
        "title": title,
        "tags": tags
    }
    
    print(f"Uploading '{title}' to Supabase database...")
    try:
        supabase.table("movies").upsert(movie_record).execute()
        print("✅ Successfully saved to Supabase!")
    except Exception as e:
        print(f"❌ Failed to upload to Supabase: {e}")
        sys.exit(1)

    # Load to Pinecone
    print("Connecting to Pinecone...")
    pc = Pinecone(api_key=args.pinecone_api_key)
    index = pc.Index(INDEX_NAME)
    
    pinecone_record = [
        (str(movie_id), vector_embedding, {"title": title, "tags": tags})
    ]
    
    print(f"Uploading Vector Embedding to Pinecone index '{INDEX_NAME}'...")
    try:
        index.upsert(vectors=pinecone_record)
        print("✅ Successfully saved to Pinecone!")
    except Exception as e:
        print(f"❌ Failed to upload to Pinecone: {e}")
        sys.exit(1)

    print("\n🎉 ETL Pipeline Complete! The movie is now live in your application.")

if __name__ == "__main__":
    main()
