import argparse
import pickle
import pandas as pd
from supabase import create_client, Client
import os
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="Upload movies to Supabase")
    parser.add_argument("--api-key", default=os.getenv("SUPABASE_KEY"), help="Supabase API Key")
    args = parser.parse_args()

    if not args.api_key:
        print("Error: Supabase API Key is missing. Please set SUPABASE_KEY in .env or pass --api-key.")
        return

    SUPABASE_URL = os.getenv("SUPABASE_URL", "https://jckukarepzqjiksscozi.supabase.co")
    SUPABASE_KEY = args.api_key

    print("Connecting to Supabase...")
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

    print("Loading local movie data...")
    movie_dict = pickle.load(open('movie_dict.pkl', 'rb'))
    df = pd.DataFrame(movie_dict)
    
    # Remove any duplicate movie_ids that might be in the dataset
    df = df.drop_duplicates(subset=['movie_id'])

    # Convert the dataframe to a list of dictionaries for Supabase
    records = []
    for _, row in df.iterrows():
        records.append({
            "movie_id": int(row['movie_id']),
            "title": str(row['title']),
            "tags": str(row['tags'])
        })

    print(f"Ready to upload {len(records)} movies to Supabase.")
    
    # Upload in batches of 500
    batch_size = 500
    for i in range(0, len(records), batch_size):
        batch = records[i:i+batch_size]
        try:
            # We use upsert so it doesn't fail if the movie already exists
            response = supabase.table("movies").upsert(batch).execute()
            print(f"Successfully uploaded batch {i} to {i+len(batch)}")
        except Exception as e:
            print(f"Error uploading batch {i}: {e}")

    print("Upload complete!")

if __name__ == "__main__":
    main()
