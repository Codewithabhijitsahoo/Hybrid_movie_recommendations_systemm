import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import Layout from "@/components/Layout";
import HeroBanner from "@/components/HeroBanner";
import MovieCarousel from "@/components/MovieCarousel";
import { SkeletonRow } from "@/components/SkeletonCard";
import SEOHead from "@/components/SEOHead";
import { getMovies, getUserRecommendations, type Movie } from "@/services/api";

const Index = () => {
  const [movies, setMovies] = useState<Movie[]>([]);
  const [recommended, setRecommended] = useState<Movie[]>([]);
  const [loading, setLoading] = useState(true);

  const user = localStorage.getItem("user") ? JSON.parse(localStorage.getItem("user")!) : null;

  useEffect(() => {
    const load = async () => {
      const [all, recs] = await Promise.all([
        getMovies(),
        user ? getUserRecommendations(user.id) : Promise.resolve([]),
      ]);
      setMovies(all);
      setRecommended(recs);
      setLoading(false);
    };
    load();
  }, []);

  const trending = movies.slice(0, 6);
  const popular = movies.slice(3, 10);
  const topRated = [...movies].sort((a, b) => b.rating - a.rating).slice(0, 6);
  const hero = movies[0];

  return (
    <Layout>
      <SEOHead
        title="Home"
        description="Discover movies you'll love with CineMatch — an AI-powered hybrid recommendation system combining collaborative and content-based filtering."
        keywords="movie recommendations, AI movies, Netflix alternative, trending movies, top rated films"
      />

      {loading ? (
        <div className="pt-24 container mx-auto px-4 space-y-12">
          <SkeletonRow />
          <SkeletonRow />
          <SkeletonRow />
        </div>
      ) : (
        <>
          {hero && <HeroBanner movie={hero} />}

          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
            className="container mx-auto px-4 space-y-12 -mt-16 relative z-10 pb-8"
          >
            <MovieCarousel title="🔥 Trending Now" movies={trending} />
            <MovieCarousel title="⭐ Popular Movies" movies={popular} />
            <MovieCarousel title="🏆 Top Rated" movies={topRated} />
            {recommended.length > 0 && (
              <MovieCarousel title="🎯 Recommended for You" movies={recommended} />
            )}
          </motion.div>
        </>
      )}
    </Layout>
  );
};

export default Index;
