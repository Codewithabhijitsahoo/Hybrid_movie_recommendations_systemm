# 🎬 Flick Finder: Enterprise Hybrid AI Movie Recommendation System

Flick Finder is a state-of-the-art, full-stack hybrid movie search and recommendation engine. It bridges **Collaborative Filtering** (leveraging Supabase DB user ratings and likes) with **Semantic Content-Based Filtering** (using local PyTorch sentence-transformer embeddings paired with a high-performance Pinecone Vector Database). 

The result is a highly responsive, visually stunning web application that allows users to find movies via direct title matching, semantic concepts (e.g., "space exploration with mind-bending time travel"), and personalized recommendations customized to their taste profile.

---

## 🚀 Key Features

* **Dual-Engine Search & Recommendation**:
  * **Direct title lookup**: Instantly checks titles using fast local caching and high-accuracy fuzzy matching (`RapidFuzz`).
  * **Semantic "Vibe" Search**: Uses neural embeddings (`sentence-transformers/all-MiniLM-L6-v2`) and cosine similarity in **Pinecone** to discover movies by concepts, plot points, and keywords.
* **Smart Hybrid Collaborative Filtering**: Runs real-time user-based filtering. If a user has rated/liked movies, the system builds a score matrix, calculates correlations with other similar user profiles, and surfaces personalized movies.
* **Resilient Automated ETL Pipeline**: Bulk imports TMDB movies (up to 10k+), extracts genres, directors, cast, and summaries, compiles semantic tags, generates high-density embeddings, and upserts them to Pinecone and Supabase.
* **Premium Cinematic UI**: Built with a dark mode glassmorphism interface, smooth Framer Motion micro-animations, skeleton shimmers, and responsive layouts.

---

## 🛠️ System Architecture

```mermaid
graph TD
    UI[Vite React Frontend] -->|HTTPS REST Requests| API[Flask Backend API]
    API -->|1. Fuzzy Matching & Cache Lookup| RF[RapidFuzz WRatio]
    API -->|2. Dense Semantic Vectorizing| PyT[PyTorch sentence-transformers]
    API -->|3. Cosine Similarity Index Queries| PC[Pinecone Vector DB]
    API -->|4. Catalog, Ratings, & Interaction History| SB[Supabase DB]
    API -->|5. Realtime Metadata Enrichment| TM[TMDB API]
```

---

## 📂 Project Structure

```text
├── backend/
│   ├── .env.example             # Template for API keys
│   ├── app.py                   # Main Flask API Server
│   ├── bulk_tmdb_import.py      # Resilient TMDB to Supabase/Pinecone ETL
│   ├── embeddings.py            # Local Sentence-Transformers initialization
│   ├── requirements.txt         # Documented backend dependencies
│   ├── upload_to_supabase.py    # Seed data script for Supabase
│   ├── upsert_to_pinecone.py    # Seed vector generator for Pinecone
│   └── user_recomed.py          # CLI vector search testing utility
├── src/
│   ├── components/              # UI Components (Navbar, MovieCard, Layout)
│   ├── pages/                   # Single-Page Views (Home, Search, Details)
│   ├── services/                # API integration layer
│   ├── App.tsx                  # React Main router and routing definitions
│   └── main.tsx                 # Vite mounting entrypoint
└── ARCHITECTURE.md              # In-depth architectural specifications
```

---

## ⚙️ Local Setup Guide

### 1. Database Setup (Supabase)
In your Supabase project, execute the following SQL schema to create the required tables:

```sql
-- Create Movies Table
CREATE TABLE public.movies (
    movie_id BIGINT PRIMARY KEY,
    title TEXT NOT NULL,
    tags TEXT NOT NULL
);

-- Create Ratings Table
CREATE TABLE public.ratings (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    movie_id BIGINT REFERENCES public.movies(movie_id) ON DELETE CASCADE,
    rating DOUBLE PRECISION NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create Likes Table
CREATE TABLE public.likes (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    movie_id BIGINT REFERENCES public.movies(movie_id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

---

### 2. Backend Environment Setup (`backend`)
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create your local environment file:
   ```bash
   cp .env.example .env
   ```
3. Fill in your credentials inside `backend/.env`:
   ```env
   SUPABASE_URL=https://your-project-ref.supabase.co
   SUPABASE_KEY=your-supabase-anon-key
   PINECONE_API_KEY=your-pinecone-api-key
   TMDB_API_KEY=your-tmdb-api-key
   ```
4. Install backend dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the Flask server:
   ```bash
   python app.py
   ```
   *(Backend runs locally on `http://127.0.0.1:5000`)*

---

### 3. Frontend Setup
1. Navigate back to the root directory:
   ```bash
   cd ..
   ```
2. Install Node dependencies:
   ```bash
   npm install
   ```
3. Launch the hot-reloading development server:
   ```bash
   npm run dev
   ```
   *(Frontend runs locally on `http://localhost:8081`)*

---

## 🔄 Running the ETL Pipeline

To import movies in bulk (e.g., target 10,000 popular titles) and automatically generate vector embeddings for semantic searches:

```bash
cd backend
python bulk_tmdb_import.py --target-total 10000
```
This script features **automatic retry logic, rate-limit avoidance, duplicate-filtering (O(1)), and safe batch updates** across both Supabase and Pinecone.

---

## 📝 Documentations
For deep-dive developer guidelines, routing workflows, fallback algorithms, and detailed database schemas, check out **[ARCHITECTURE.md](file:///d:/flick-finder/ARCHITECTURE.md)** in the project root.
