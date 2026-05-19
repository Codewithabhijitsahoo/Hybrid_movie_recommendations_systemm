# Flick-Finder Backend: AI-Powered Movie Recommendation Engine

This backend system powers a movie recommendation engine using Semantic Search (Vector Embeddings) to find movies based on plot descriptions, genres, and cast/crew data.

## 🚀 Key Features

- **Automated ETL Pipeline**: Fetches real-time "Now Playing" movies from TMDB API.
- **AI-Powered Search**: Uses the `all-MiniLM-L6-v2` transformer model to generate 384-dimensional vector embeddings for movies.
- **Vector Database**: Stores and queries embeddings in **Pinecone** for ultra-fast semantic similarity search.
- **Relational Metadata**: Stores movie metadata (Title, ID, Tags) in **Supabase** for easy management and display.
- **Bulk Import**: Capable of fetching and processing thousands of movies from TMDB's "Popular" database.

## 🛠️ System Architecture

1.  **Extract**: Scripts pull movie data from TMDB (The Movie Database) API.
2.  **Transform**: 
    - Combined "tags" are created from: `Overview + Genres + Top 3 Cast + Director`.
    - The `SentenceTransformer` model converts these tags into a mathematical vector (embedding).
3.  **Load**: 
    - Movie metadata is upserted to **Supabase** SQL tables.
    - Vector embeddings are upserted to a **Pinecone** Serverless Index.

## 📂 Core Scripts

| File | Purpose |
| :--- | :--- |
| `tmdb_etl_pipeline.py` | The main automated script to keep the database updated with the latest releases. |
| `bulk_tmdb_import.py` | A robust script to fetch thousands of popular movies (Target: 10,000) with automatic retries. |
| `app.py` | The entry point for the backend logic/API. |
| `upsert_to_pinecone.py` | Legacy script to move local `.pkl` data into the Pinecone cloud. |
| `upload_to_supabase.py` | Legacy script to move local `.pkl` data into the Supabase cloud. |
| `user_recomed.py` | A CLI tool to test semantic search recommendations locally. |

## ☁️ Cloud & Automation Ready

- **Model Loading**: The scripts are configured to automatically download the AI model from HuggingFace, making them compatible with cloud environments (GitHub Actions, AWS, Heroku).
- **Security**: The scripts support both hardcoded default keys (for local testing) and Environment Variables (for secure cloud deployment).
- **Robustness**: Integrated `try-except` blocks with retries to handle TMDB API connection drops and network glitches.

## ⚙️ Setup Instructions

1.  **Activate Environment**: 
    `.\venv\Scripts\activate` (Windows)
2.  **Install Dependencies**: 
    `pip install -r requirements.txt`
3.  **Run ETL**: 
    `python tmdb_etl_pipeline.py`
