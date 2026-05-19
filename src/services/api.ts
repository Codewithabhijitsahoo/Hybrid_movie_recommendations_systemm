const API_BASE = "http://localhost:5000";

export interface Movie {
  id: number;
  title: string;
  poster: string;
  overview: string;
  rating: number;
  genres: string[];
  year: number;
  backdrop: string;
  cast?: string[];
  match_type?: string;
  collab_score?: number;
}

export interface User {
  id: string;
  name: string;
  email: string;
}

export const getMovies = async (): Promise<Movie[]> => {
  const res = await fetch(`${API_BASE}/movies`);
  if (!res.ok) throw new Error("Failed to fetch movies");
  return res.json();
};

export const getMovieById = async (id: number): Promise<Movie> => {
  const res = await fetch(`${API_BASE}/movies/${id}`);
  if (!res.ok) throw new Error("Movie not found");
  return res.json();
};

export const getRecommendations = async (movieId: number): Promise<Movie[]> => {
  const res = await fetch(`${API_BASE}/recommend?movie_id=${movieId}`);
  if (!res.ok) throw new Error("Failed to fetch recommendations");
  return res.json();
};

export const getUserRecommendations = async (userId: string): Promise<Movie[]> => {
  const res = await fetch(`${API_BASE}/user_recommend?user_id=${userId}`);
  if (!res.ok) throw new Error("Failed to fetch user recommendations");
  return res.json();
};

export const searchMovies = async (query: string): Promise<Movie[]> => {
  const res = await fetch(`${API_BASE}/search?q=${encodeURIComponent(query)}`);
  if (!res.ok) throw new Error("Search failed");
  return res.json();
};

export const loginUser = async (email: string, password: string) => {
  const res = await fetch(`${API_BASE}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.error || "Invalid credentials");
  }
  return res.json();
};

export const signupUser = async (name: string, email: string, password: string) => {
  const res = await fetch(`${API_BASE}/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, email, password }),
  });
  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.error || "Signup failed");
  }
  return res.json();
};

export const rateMovie = async (userId: string, movieId: number, rating: number) => {
  const res = await fetch(`${API_BASE}/rate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_id: userId, movie_id: movieId, rating }),
  });
  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.error || "Failed to rate movie");
  }
  return res.json();
};

export const ALL_GENRES = ["Action", "Adventure", "Comedy", "Crime", "Drama", "Horror", "Music", "Romance", "Sci-Fi", "Thriller"];
