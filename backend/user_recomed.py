import argparse
import os
from dotenv import load_dotenv
from pinecone import Pinecone
from embeddings import get_embedding_model

# Load environment configuration
load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="Get movie recommendations from Pinecone.")
    parser.add_argument("--api-key", type=str, default=os.getenv("PINECONE_API_KEY"), help="Pinecone API Key")
    parser.add_argument("--index-name", type=str, default="movies-index", help="Name of the Pinecone index")
    args = parser.parse_args()
    
    if not args.api_key:
        print("Error: Pinecone API Key is missing. Please set PINECONE_API_KEY in .env or pass --api-key.")
        return

    model = get_embedding_model()

    print("Connecting to Pinecone...")
    pc = Pinecone(api_key=args.api_key)
    
    # Check if index exists before querying
    if args.index_name not in pc.list_indexes().names():
        print(f"Error: Index '{args.index_name}' does not exist. Please run the upsert script first.")
        return

    index = pc.Index(args.index_name)

    print("\n--- Movie Recommendation System ---")
    print("Type 'exit' or 'quit' to stop.")
    
    while True:
        query = input("\nWhat kind of movie are you looking for? (e.g., 'scifi', 'romantic comedy'): ")
        if query.lower() in ['exit', 'quit']:
            break
            
        if not query.strip():
            continue
            
        print("Searching...")
        # Convert the query into a vector embedding
        query_vector = model.embed_query(query)
        
        # Query Pinecone for the top 5 most similar vectors
        response = index.query(
            vector=query_vector,
            top_k=5,
            include_metadata=True
        )
        
        # Display the results
        if not response.matches:
            print("No recommendations found.")
        else:
            print("\nHere are your top recommendations:")
            for i, match in enumerate(response.matches, 1):
                title = match.metadata.get('title', 'Unknown Title')
                score = match.score
                print(f"{i}. {title} (Similarity: {score:.4f})")

if __name__ == "__main__":
    main()
