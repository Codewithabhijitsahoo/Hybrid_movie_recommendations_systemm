import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Search as SearchIcon } from "lucide-react";
import { motion } from "framer-motion";
import Layout from "@/components/Layout";
import MovieCard from "@/components/MovieCard";
import SEOHead from "@/components/SEOHead";
import { searchMovies, getMovies, type Movie } from "@/services/api";

const SearchPage = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const query = searchParams.get("q") || "";
  const [input, setInput] = useState(query);
  const [results, setResults] = useState<Movie[]>([]);
  const [allMovies, setAllMovies] = useState<Movie[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getMovies().then(setAllMovies);
  }, []);

  useEffect(() => {
    if (!query) {
      setResults([]);
      return;
    }
    setLoading(true);
    searchMovies(query).then((r) => {
      setResults(r);
      setLoading(false);
    });
  }, [query]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (input.trim()) setSearchParams({ q: input.trim() });
  };

  const displayMovies = query ? results : allMovies;

  return (
    <Layout>
      <SEOHead
        title={query ? `Search: ${query}` : "Browse Movies"}
        description={query ? `Search results for "${query}" on CineMatch` : "Browse and discover movies on CineMatch"}
        keywords="search movies, find films, movie database"
      />

      <div className="pt-24 container mx-auto px-4">
        <form onSubmit={handleSearch} className="max-w-2xl mx-auto mb-12">
          <div className="relative">
            <SearchIcon className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground" size={20} />
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Search movies, genres, actors..."
              className="w-full bg-secondary text-foreground rounded-lg pl-12 pr-4 py-4 text-lg outline-none focus:ring-2 focus:ring-primary transition-shadow"
              autoFocus
            />
          </div>
        </form>

        <h1 className="font-display text-3xl text-foreground mb-6">
          {query ? `Results for "${query}"` : "Browse All Movies"}
        </h1>

        {loading ? (
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {Array.from({ length: 12 }).map((_, i) => (
              <div key={i} className="aspect-[2/3] rounded-lg bg-muted animate-shimmer" style={{ backgroundSize: "200% 100%", backgroundImage: "linear-gradient(90deg, hsl(var(--muted)) 25%, hsl(var(--surface)) 50%, hsl(var(--muted)) 75%)" }} />
            ))}
          </div>
        ) : displayMovies.length === 0 ? (
          <p className="text-muted-foreground text-center py-20">No movies found. Try a different search.</p>
        ) : (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4"
          >
            {displayMovies.map((movie) => (
              <MovieCard key={movie.id} movie={movie} />
            ))}
          </motion.div>
        )}
      </div>
    </Layout>
  );
};

export default SearchPage;
