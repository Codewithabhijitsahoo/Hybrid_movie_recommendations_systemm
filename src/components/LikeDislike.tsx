import { useState } from "react";
import { ThumbsUp, ThumbsDown } from "lucide-react";
import { motion } from "framer-motion";
import { rateMovie } from "@/services/api";
import { toast } from "sonner";

const LikeDislike = ({ movieId }: { movieId: number }) => {
  const [status, setStatus] = useState<"liked" | "disliked" | null>(null);

  const toggle = async (type: "liked" | "disliked") => {
    const userStr = localStorage.getItem("user");
    if (!userStr) {
      toast.error("Please sign in to rate movies");
      return;
    }

    const user = JSON.parse(userStr);
    const newStatus = status === type ? null : type;
    
    // If un-toggling, we might want to delete the rating or just set it to some neutral value.
    // For now, let's just update if toggling on or changing.
    if (!newStatus) return; // Do nothing on untoggle for now, or could set to neutral

    const ratingVal = type === "liked" ? 5 : 1;
    
    try {
      await rateMovie(user.id, movieId, ratingVal);
      setStatus(type);
      toast.success(type === "liked" ? "Added to your likes!" : "Marked as disliked");
    } catch (error) {
      toast.error("Failed to save rating");
    }
  };

  return (
    <div className="flex items-center gap-3">
      <motion.button
        whileTap={{ scale: 0.85 }}
        onClick={() => toggle("liked")}
        className={`p-2 rounded-full border transition-colors ${status === "liked" ? "bg-primary border-primary text-primary-foreground" : "border-border text-muted-foreground hover:text-foreground"}`}
        aria-label={`Like movie ${movieId}`}
      >
        <ThumbsUp size={18} />
      </motion.button>
      <motion.button
        whileTap={{ scale: 0.85 }}
        onClick={() => toggle("disliked")}
        className={`p-2 rounded-full border transition-colors ${status === "disliked" ? "bg-destructive border-destructive text-destructive-foreground" : "border-border text-muted-foreground hover:text-foreground"}`}
        aria-label={`Dislike movie ${movieId}`}
      >
        <ThumbsDown size={18} />
      </motion.button>
    </div>
  );
};

export default LikeDislike;
