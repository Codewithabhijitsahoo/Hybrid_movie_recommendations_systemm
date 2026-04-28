import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { Star, Calendar, ArrowLeft } from "lucide-react";
import { motion } from "framer-motion";
import Layout from "@/components/Layout";
import MovieCarousel from "@/components/MovieCarousel";
import LikeDislike from "@/components/LikeDislike";
import SEOHead from "@/components/SEOHead";
import { getMovieById, getRecommendations, type Movie } from "@/services/api";

const MovieDetails = () => {
  const { id } = useParams<{ id: string }>();
  const [movie, setMovie] = useState<Movie | null>(null);
  const [similar, setSimilar] = useState<Movie[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      if (!id) return;
      setLoading(true);
      const [m, recs] = await Promise.all([
        getMovieById(Number(id)),
        getRecommendations(Number(id)),
      ]);
      setMovie(m || null);
      setSimilar(recs);
      setLoading(false);
      window.scrollTo(0, 0);
    };
    load();
  }, [id]);

  if (loading) {
    return (
      <Layout>
        <div className="pt-24 container mx-auto px-4">
          <div className="h-96 bg-muted animate-shimmer rounded-lg" style={{ backgroundSize: "200% 100%", backgroundImage: "linear-gradient(90deg, hsl(var(--muted)) 25%, hsl(var(--surface)) 50%, hsl(var(--muted)) 75%)" }} />
        </div>
      </Layout>
    );
  }

  if (!movie) {
    return (
      <Layout>
        <div className="pt-24 container mx-auto px-4 text-center">
          <h1 className="font-display text-4xl text-foreground">Movie Not Found</h1>
          <Link to="/" className="text-primary mt-4 inline-block">← Back to Home</Link>
        </div>
      </Layout>
    );
  }

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Movie",
    name: movie.title,
    image: movie.poster,
    description: movie.overview,
    datePublished: String(movie.year || ""),
    genre: movie.genres || [],
    aggregateRating: {
      "@type": "AggregateRating",
      ratingValue: movie.rating || 0,
      bestRating: 10,
    },
  };

  return (
    <Layout>
      <SEOHead
        title={movie.title}
        description={movie.overview}
        keywords={(movie.genres?.join(", ") ?? "") + ", " + movie.title}
        ogImage={movie.poster}
        type="video.movie"
        jsonLd={jsonLd}
      />

      {/* Backdrop */}
      <div className="relative h-[50vh] md:h-[60vh] overflow-hidden">
        <img
          src={movie.backdrop || movie.poster}
          alt={`${movie.title} backdrop`}
          className="absolute inset-0 w-full h-full object-cover"
        />
        <div className="absolute inset-0" style={{ background: "var(--gradient-hero)" }} />
        <div className="absolute inset-0 bg-background/50" />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        className="container mx-auto px-4 -mt-40 relative z-10"
      >
        <Link to="/" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground mb-6 transition-colors">
          <ArrowLeft size={14} /> Back
        </Link>

        <div className="flex flex-col md:flex-row gap-8">
          {/* Poster */}
          <img
            src={movie.poster}
            alt={`${movie.title} poster`}
            className="w-48 md:w-64 rounded-lg shadow-2xl flex-shrink-0 self-start"
          />

          {/* Info */}
          <div className="flex-1">
            <h1 className="font-display text-4xl md:text-6xl text-foreground mb-3">
              {movie.title}
            </h1>

            <div className="flex flex-wrap items-center gap-4 mb-6">
              <div className="flex items-center gap-1">
                <Star size={16} className="text-yellow-400 fill-yellow-400" />
                <span className="font-semibold text-foreground">{movie.rating}</span>
                <span className="text-muted-foreground text-sm">/10</span>
              </div>
              <div className="flex items-center gap-1 text-muted-foreground text-sm">
                <Calendar size={14} /> {movie.year}
              </div>
              <LikeDislike movieId={movie.id} />
            </div>

            <div className="flex flex-wrap gap-2 mb-6">
              {movie.genres?.map((g) => (
                <span key={g} className="text-xs px-3 py-1 rounded-full bg-secondary text-secondary-foreground border border-border">
                  {g}
                </span>
              ))}
            </div>

            <h2 className="font-display text-xl text-foreground mb-2">Overview</h2>
            <p className="text-foreground/70 leading-relaxed mb-6">{movie.overview}</p>

            {movie.cast && movie.cast.length > 0 && (
              <>
                <h2 className="font-display text-xl text-foreground mb-2">Cast</h2>
                <p className="text-muted-foreground text-sm">{movie.cast.join(", ")}</p>
              </>
            )}
          </div>
        </div>

        <div className="mt-16 space-y-12">
          <MovieCarousel title="Similar Movies" movies={similar} />
        </div>
      </motion.div>
    </Layout>
  );
};

export default MovieDetails;
