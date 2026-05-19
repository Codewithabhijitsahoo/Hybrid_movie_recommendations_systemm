import { Link } from "react-router-dom";
import { Star } from "lucide-react";
import { motion } from "framer-motion";
import type { Movie } from "@/services/api";
import { useState } from "react";

const MovieCard = ({ movie }: { movie: Movie }) => {
  const [imgLoaded, setImgLoaded] = useState(false);

  return (
    <Link to={`/movie/${movie.id}`} aria-label={`View details for ${movie.title}`}>
      <motion.article
        whileHover={{ scale: 1.05, y: -8 }}
        transition={{ type: "spring", stiffness: 300, damping: 20 }}
        className="relative group rounded-lg overflow-hidden bg-card flex-shrink-0 w-[150px] sm:w-[180px] md:w-[200px] cursor-pointer"
        style={{ boxShadow: "var(--shadow-card)" }}
      >
        {/* Skeleton */}
        {!imgLoaded && (
          <div className="aspect-[2/3] bg-muted animate-shimmer" style={{ backgroundSize: "200% 100%", backgroundImage: "linear-gradient(90deg, hsl(var(--muted)) 25%, hsl(var(--surface)) 50%, hsl(var(--muted)) 75%)" }} />
        )}
        <img
          src={movie.poster}
          alt={`${movie.title} movie poster`}
          loading="lazy"
          onLoad={() => setImgLoaded(true)}
          className={`aspect-[2/3] w-full object-cover transition-opacity duration-300 ${imgLoaded ? "opacity-100" : "opacity-0 absolute"}`}
        />
        
        {/* Overlay */}
        <div className="absolute inset-0 bg-gradient-to-t from-background/95 via-background/30 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex flex-col justify-end p-3">
          <h3 className="font-semibold text-sm text-foreground leading-tight truncate">{movie.title}</h3>
          <div className="flex items-center gap-1 mt-1">
            <Star size={12} className="text-yellow-400 fill-yellow-400" />
            <span className="text-xs text-foreground/80">{movie.rating}</span>
            <span className="text-xs text-muted-foreground ml-auto">{movie.year}</span>
          </div>
        </div>
      </motion.article>
    </Link>
  );
};

export default MovieCard;
