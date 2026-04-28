import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { Check } from "lucide-react";
import SEOHead from "@/components/SEOHead";
import { ALL_GENRES } from "@/services/api";
import { toast } from "sonner";

const Onboarding = () => {
  const [step, setStep] = useState(0);
  const [selectedGenres, setSelectedGenres] = useState<string[]>([]);
  const navigate = useNavigate();

  const toggleGenre = (g: string) => {
    setSelectedGenres((prev) =>
      prev.includes(g) ? prev.filter((x) => x !== g) : [...prev, g]
    );
  };

  const handleFinish = () => {
    localStorage.setItem("preferences", JSON.stringify({ genres: selectedGenres }));
    toast.success("Preferences saved! Enjoy your recommendations.");
    navigate("/");
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center px-4">
      <SEOHead title="Get Started" description="Set up your movie preferences for personalized recommendations" />
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="w-full max-w-lg glass rounded-xl p-8"
      >
        {/* Progress */}
        <div className="flex gap-2 mb-8">
          {[0, 1].map((s) => (
            <div key={s} className={`h-1 flex-1 rounded-full transition-colors ${step >= s ? "bg-primary" : "bg-muted"}`} />
          ))}
        </div>

        <AnimatePresence mode="wait">
          {step === 0 && (
            <motion.div key="step0" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
              <h1 className="font-display text-3xl text-foreground mb-2">Welcome to CineMatch! 🎬</h1>
              <p className="text-muted-foreground mb-8">Let's personalize your experience. Select your favorite genres.</p>

              <div className="grid grid-cols-2 gap-3 mb-8">
                {ALL_GENRES.map((genre) => {
                  const selected = selectedGenres.includes(genre);
                  return (
                    <button
                      key={genre}
                      onClick={() => toggleGenre(genre)}
                      className={`flex items-center gap-2 px-4 py-3 rounded-lg border text-sm font-medium transition-all ${
                        selected
                          ? "bg-primary text-primary-foreground border-primary"
                          : "bg-secondary text-secondary-foreground border-border hover:border-muted-foreground"
                      }`}
                    >
                      {selected && <Check size={14} />}
                      {genre}
                    </button>
                  );
                })}
              </div>

              <button
                onClick={() => setStep(1)}
                disabled={selectedGenres.length === 0}
                className="w-full bg-primary text-primary-foreground py-2.5 rounded-md font-semibold hover:opacity-90 transition-opacity disabled:opacity-50"
              >
                Continue
              </button>
            </motion.div>
          )}

          {step === 1 && (
            <motion.div key="step1" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
              <h1 className="font-display text-3xl text-foreground mb-2">Almost Done! 🎯</h1>
              <p className="text-muted-foreground mb-4">Your selected genres:</p>
              <div className="flex flex-wrap gap-2 mb-8">
                {selectedGenres.map((g) => (
                  <span key={g} className="text-xs px-3 py-1.5 rounded-full bg-primary text-primary-foreground font-medium">{g}</span>
                ))}
              </div>
              <p className="text-muted-foreground text-sm mb-8">
                We'll use your preferences along with collaborative filtering to recommend movies you'll love.
              </p>
              <div className="flex gap-3">
                <button onClick={() => setStep(0)} className="flex-1 bg-secondary text-secondary-foreground py-2.5 rounded-md font-semibold hover:bg-surface-hover transition-colors">
                  Back
                </button>
                <button onClick={handleFinish} className="flex-1 bg-primary text-primary-foreground py-2.5 rounded-md font-semibold hover:opacity-90 transition-opacity">
                  Start Exploring
                </button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>
    </div>
  );
};

export default Onboarding;
