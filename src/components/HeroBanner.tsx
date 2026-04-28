import { motion } from "framer-motion";
import { Play, Info } from "lucide-react";
import { Link } from "react-router-dom";
import type { Movie } from "@/services/api";

const HeroBanner = ({ movie }: { movie: Movie }) => {
  const bg = movie.backdrop || movie.poster;

  return (
    <section className="relative h-[70vh] md:h-[85vh] w-full overflow-hidden" aria-label="Featured movie">
      <img
        src={bg}
        alt={`${movie.title} backdrop`}
        className="absolute inset-0 w-full h-full object-cover"
      />
      <div className="absolute inset-0" style={{ background: "var(--gradient-hero)" }} />
      <div className="absolute inset-0 bg-background/40" />

      <div className="relative container mx-auto h-full flex items-end pb-20 md:pb-28 px-4">
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, ease: "easeOut" }}
          className="max-w-xl"
        >
          <h1 className="font-display text-5xl md:text-7xl text-foreground leading-none mb-4">
            {movie.title}
          </h1>
          <p className="text-foreground/70 text-sm md:text-base leading-relaxed mb-6 line-clamp-3">
            {movie.overview}
          </p>
          <div className="flex gap-3">
            <Link
              to={`/movie/${movie.id}`}
              className="flex items-center gap-2 bg-primary text-primary-foreground px-6 py-2.5 rounded-md font-semibold text-sm hover:opacity-90 transition-opacity"
            >
              <Play size={16} fill="currentColor" /> Watch Now
            </Link>
            <Link
              to={`/movie/${movie.id}`}
              className="flex items-center gap-2 bg-secondary text-secondary-foreground px-6 py-2.5 rounded-md font-semibold text-sm hover:bg-surface-hover transition-colors"
            >
              <Info size={16} /> More Info
            </Link>
          </div>
        </motion.div>
      </div>
    </section>
  );
};

export default HeroBanner;
