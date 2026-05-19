import pickle
import pandas as pd
from pinecone import Pinecone, ServerlessSpec
from langchain_huggingface import HuggingFaceEmbeddings
import os
import argparse
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="Upsert movie embeddings to Pinecone.")
    parser.add_argument("--api-key", type=str, default=os.getenv("PINECONE_API_KEY"), help="Pinecone API Key")
    parser.add_argument("--index-name", type=str, default="movies-index", help="Name of the Pinecone index")
    args = parser.parse_args()
    
    if not args.api_key:
        print("Error: Pinecone API Key is missing. Please set PINECONE_API_KEY in .env or pass --api-key.")
        return

    print("Loading data...")
    # Load movie data
    movie_dict = pickle.load(open('movie_dict.pkl', 'rb'))
    df = pd.DataFrame(movie_dict)

    print("Initializing embedding model...")
    # Initialize the HuggingFaceEmbeddings model from local path
    model = HuggingFaceEmbeddings(
        model_name=r"D:\huggingface_models\hub\models--sentence-transformers--all-MiniLM-L6-v2\snapshots\c9745ed1d9f207416be6d2e6f8de32d1f16199bf",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

    print("Connecting to Pinecone...")
    # Initialize Pinecone
    pc = Pinecone(api_key=args.api_key)

    # Check if index exists, if not, create it
    if args.index_name not in pc.list_indexes().names():
        print(f"Creating index '{args.index_name}'...")
        pc.create_index(
            name=args.index_name,
            dimension=384, # Match the dimension of the embedding model
            metric='cosine',
            spec=ServerlessSpec(
                cloud='aws',
                region='us-east-1' # You can change the region if needed
            )
        )
    
    index = pc.Index(args.index_name)

    print("Generating embeddings and upserting...")
    batch_size = 100
    for i in range(0, len(df), batch_size):
        batch = df.iloc[i:i+batch_size]
        
        # We will use the 'tags' column for generating the embedding
        # If 'tags' is not a string, convert it or join it
        texts = batch['tags'].fillna("").astype(str).tolist()
        
        # Generate embeddings
        embeddings = model.embed_documents(texts)
        
        # Prepare vectors for upsert
        vectors = []
        for j, (_, row) in enumerate(batch.iterrows()):
            # Use movie_id or title as ID
            vector_id = str(row['movie_id'])
            
            # Add any metadata you want to retrieve later
            metadata = {
                "title": str(row.get('title', '')),
                "tags": str(row.get('tags', ''))
            }
            
            vectors.append((vector_id, embeddings[j], metadata))
        
        # Upsert the batch
        index.upsert(vectors=vectors)
        print(f"Upserted batch {i} to {i+len(batch)}")

    print("Done!")

if __name__ == "__main__":
    main()
