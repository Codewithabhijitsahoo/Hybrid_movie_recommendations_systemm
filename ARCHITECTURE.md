# Flick Finder: Enterprise Hybrid Movie Recommendation System Architecture

This document specifies the actual production architecture of the **Flick Finder AI-Powered Movie Recommendation System**, documenting how the frontend web application, Flask API backend, Supabase DB, Pinecone Vector DB, local PyTorch sentence-embedding engines, and external TMDB enrichment pipelines coordinate to deliver high-performance search and personalized recommendations.

---

## 1. System Topology & Tech Stack

```mermaid
graph TD
    UI[Vite React Frontend: Port 8080] -->|HTTPS REST Requests| API[Flask Backend: Port 5000]
    API -->|1. Fuzzy Matching & Cache Lookup| RF[RapidFuzz WRatio]
    API -->|2. Local Embedding Vectors| PyT[PyTorch / sentence-transformers]
    API -->|3. Cosine Similarity Queries| PC[Pinecone Vector Database]
    API -->|4. Catalog, Likes, Ratings, & Profiles| SB[Supabase DB]
    API -->|5. Poster & Cast Profiles| TM[TMDB API]
```

* **Frontend UI**: Built with React (TypeScript), Vite, Tailwind CSS, Framer Motion, and Radix UI primitives. It serves a single-page responsive UI optimized for desktop and mobile displays.
* **Backend Services**: Powered by Flask (Python 3.11+). Orchestrates routing, local machine learning inferencing, and database caching.
* **Database Layer (Structured)**: Supabase PostgreSQL database handles user accounts, transactional tables (ratings, likes, profiles), and cached movie metadata.
* **Database Layer (Unstructured/Vectors)**: Pinecone Vector Database index stores 384-dimensional dense vectors representing the textual semantics of each movie (overview, genres, keywords, cast, crew).
* **AI & Embedding Engine**: Uses local PyTorch running `sentence-transformers` (`all-MiniLM-L6-v2`) to perform lightning-fast CPU/GPU semantic text-embeddings.
* **Metadata Enrichment**: Communicates dynamically with the TMDB API to enrich local movie entries with high-resolution posters, cast lists, and backdrops.

---

## 2. Dynamic Search Routing Layer

The system implements a smart search routing strategy in `/search` to maximize speed and bypass unnecessary neural-network inferencing overhead:

```
                          [ User Search Query ]
                                    │
                       Is the query a Movie Title?
                     (RapidFuzz WRatio Match >= 85%)
                       /                         \
                     YES                         NO
                     /                             \
        [ Exact Title Match ]              [ Semantic Concept Search ]
                 │                                   │
      * BYPASS EMBEDDING MODEL             * Load PyTorch Embedding Model
      * Extract matched movie_id           * Compute 384-dim Query Vector
      * Query Pinecone by ID               * Query Pinecone with Vector
      * match_type: exact_title            * match_type: semantic_concept
```

### Case A: Direct Movie Name Search (Fuzzy Match Lookup)
* **Logic**: When a query represents a known movie title (confidence score $\ge 85\%$ via `fuzz.WRatio` over a local memory cache of titles), the system skips embedding creation entirely.
* **Pinecone strategy**: Uses Pinecone's ID-based querying (`pinecone.query(id=str(movie_id))`).
* **Output**: The matched movie is returned with `match_type: "exact_title"` and its nearest neighbors as `match_type: "similarity"`.

### Case B: Semantic Vibe Search (Concept Embedding Lookup)
* **Logic**: If the query is descriptive (e.g. *"heartwarming sci-fi adventure in space"*), it is treated as a semantic search.
* **Embedding**: The sentence-transformer model generates a dense embedding vector from the query text.
* **Pinecone strategy**: Uses standard vector-similarity lookup (`pinecone.query(vector=query_vector)`).
* **Output**: Results are sorted by Cosine Similarity and returned with `match_type: "semantic_concept"`.

---

## 3. Multi-Tiered Hybrid Recommendation Pipeline

The `/user_recommend` endpoint serves personalized content by cascading through **four fallback tiers** to gracefully solve cold-start issues, warm-start scenarios, and active-user re-ranking:

```
                            [ Recommendation Request ]
                                        │
                            Count User Interactions
                                        │
                           Is Interactions >= 3?
                            /                 \
                          YES                  NO
                          /                     \
             [ Tier 1: Collaborative ]           Is Interactions > 0?
             * User-User Cosine Sim              /                  \
             * If fails, fallbacks to Tier 2    YES                  NO
                                                /                      \
                                  [ Tier 2: Content-Based ]       Are Genres Set?
                                  * Vector lookup on last like    /             \
                                                                YES              NO
                                                                /                  \
                                                [ Tier 3: Cold Start ]     [ Tier 4: Fallback ]
                                                * Embed fave genres        * Top popular movies
                                                * Vector search            * match_type: popular
                                                * match_type: pref
```

### Tier 1: Collaborative Filtering (Active Users)
* **Trigger**: User has $\ge 3$ ratings/interactions.
* **Method**: Build a local user-movie rating matrix, calculate **Cosine Similarity** between the active user and other database users to identify "taste twins", and compute a weighted average of their ratings on unseen movies.
* **Tag**: `match_type: "collaborative"`

### Tier 2: Content-Based Similarity (Warm Users)
* **Trigger**: User has $1 \text{ or } 2$ interactions, OR Tier 1 collaborative filtering yields no results.
* **Method**: Retrieve the user's most recent liked movie, extract its unique `movie_id`, and query Pinecone by ID to fetch structural nearest neighbors.
* **Tag**: `match_type: "similarity"`

### Tier 3: Semantic Preferences (Cold Start / Clean Accounts)
* **Trigger**: User has $0$ interactions, but has set their favorite genres in their profile.
* **Method**: Concatenate their favorite genres (e.g., `["Action", "Sci-Fi"]`), convert them to a query vector, and query Pinecone with this preference vector.
* **Tag**: `match_type: "semantic_preferences"`

### Tier 4: Catalog Fallback (Worst Case)
* **Trigger**: Empty database states, database errors, or completely blank cold-start profiles.
* **Method**: Return the first 8 popular movies from the structured database.
* **Tag**: `match_type: "popular"`

---

## 4. Structured Database Schema (Supabase)

The relational schema is optimized with specific foreign key constraints pointing to the Core Supabase Auth table (`auth.users`):

### 1. Table `public.movies`
Primary movie registry.
* `movie_id` (integer, Primary Key)
* `title` (text)
* `tags` (text, nullable)

### 2. Table `public.profiles`
Links user account metadata.
* `id` (uuid, Primary Key, Foreign Key -> `auth.users.id`)
* `email` (text, unique)
* `name` (text, nullable)
* `last_login` (timestamp with time zone)
* `created_at` (timestamp with time zone)

### 3. Table `public.user_preferences`
Tracks onboarding selections.
* `user_id` (uuid, Primary Key, Foreign Key -> `auth.users.id`)
* `favorite_genres` (text[], nullable)
* `preferred_language` (text, nullable)
* `created_at` / `updated_at` (timestamp with time zone)

### 4. Table `public.user_likes`
Saves movie likes for simple content-based matching.
* `id` (integer, Primary Key, Auto-Increment)
* `user_id` (uuid, Foreign Key -> `auth.users.id`)
* `movie_id` (integer, Foreign Key -> `public.movies.movie_id`)
* `liked_at` (timestamp with time zone)

### 5. Table `public.ratings`
Saves ratings for collaborative filtering.
* `id` (integer, Primary Key, Auto-Increment)
* `user_id` (uuid, Foreign Key -> `auth.users.id`)
* `movie_id` (integer, Foreign Key -> `public.movies.movie_id`)
* `rating` (numeric)
* `created_at` (timestamp with time zone)

> [!WARNING]
> **Security Advisory:** Row-Level Security (RLS) is disabled by default on these tables. For production deployment, you MUST enable RLS on `movies`, `ratings`, `user_preferences`, `user_likes`, and `profiles`, and define fine-grained read/write policies to secure user information.

---

## 5. Resiliency & Critical Optimizations

1. **Lazy-Loading Title Cache**: Instead of crashing on startup if Supabase database boots up slowly, the backend uses a resilient `ensure_title_cache()` helper that dynamically recreates the autocomplete and title cache on the first incoming API requests once the database recovers online.
2. **DLL Loading Sequence (Windows Critical)**: Inside `app.py`, PyTorch (`torch`) is imported at the very top before `scikit-learn` or `pandas` to resolve Intel MKL / OpenMP runtime conflicts (`WinError 1114`).
3. **CUDA Routing Force-CPU**: The environment enforces CPU routing (`os.environ["CUDA_VISIBLE_DEVICES"] = "-1"`) to prevent expensive GPU memory allocation overhead in standard web hosting environments.

---

## 6. ETL & Data Ingestion Pipelines

The system is equipped with robust Extract, Transform, and Load (ETL) ingestion mechanisms designed to scale the movie catalog safely and synchronize both relational metadata and semantic vectors:

```
    [ EXTRACT ] ──────────────► [ TRANSFORM ] ──────────────► [ LOAD ]
  * TMDB API (Now Playing)   * Load sentence-transformer   * Supabase (upsert)
  * Manual User Input        * Generate 384-dim vector     * Pinecone (upsert)
```

### 6.1 Manual Movie Ingestion Pipeline (`etl_pipeline.py`)
* **Purpose**: Allows developers to manually index custom movie records.
* **Extraction**: Collects `movie_id`, `title`, and custom keyword tags from user input.
* **Transformation**: Triggers the embedding model to build the 384-dimensional vector.
* **Loading**:
  1. **Supabase**: Performs an `upsert` to insert the metadata record into `public.movies`.
  2. **Pinecone**: Upserts the embedding vector alongside key metadata `{"title": title, "tags": tags}`.

### 6.2 Automated TMDB Bulk Ingestion Pipeline (`tmdb_etl_pipeline.py`)
* **Purpose**: Automates ingestion of new releases directly from The Movie Database (TMDB).
* **Extraction**:
  * Calls TMDB `/movie/now_playing` endpoint to extract new releases.
  * Calls `/movie/{id}?append_to_response=credits` to extract comprehensive keywords, genres, top 3 cast members, and the director.
* **Transformation**:
  * Constructs a unified, clean semantic tag string: `"{overview} {genres} {cast} {director}"`.
  * Computes the semantic vector embedding using `all-MiniLM-L6-v2`.
* **Loading**:
  * Checks for duplicates: Performs lookups in Supabase first, skipping already-indexed IDs to conserve database resources and prevent vector duplicates.
  * Upserts the metadata to the Supabase database.
  * Bulk-upserts the embedding and metadata dictionary to the Pinecone index.

