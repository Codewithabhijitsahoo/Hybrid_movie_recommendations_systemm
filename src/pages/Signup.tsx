import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Eye, EyeOff } from "lucide-react";
import { motion } from "framer-motion";
import SEOHead from "@/components/SEOHead";
import { signupUser } from "@/services/api";
import { toast } from "sonner";

const Signup = () => {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPw, setShowPw] = useState(false);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name || !email || !password) { toast.error("Please fill all fields"); return; }
    if (password.length < 6) { toast.error("Password must be at least 6 characters"); return; }
    setLoading(true);
    try {
      const user = await signupUser(name, email, password);
      localStorage.setItem("user", JSON.stringify(user));
      toast.success("Account created!");
      navigate("/onboarding");
    } catch {
      toast.error("Signup failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center px-4">
      <SEOHead title="Sign Up" description="Create a CineMatch account for personalized movie recommendations" />
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md glass rounded-xl p-8"
      >
        <Link to="/" className="font-display text-3xl text-primary block text-center mb-2">CINEMATCH</Link>
        <h1 className="font-display text-2xl text-foreground text-center mb-8">Create Account</h1>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label htmlFor="name" className="text-sm text-muted-foreground mb-1 block">Name</label>
            <input id="name" type="text" value={name} onChange={(e) => setName(e.target.value)} className="w-full bg-secondary text-foreground rounded-md px-4 py-2.5 outline-none focus:ring-2 focus:ring-primary transition-shadow" placeholder="John Doe" />
          </div>
          <div>
            <label htmlFor="email" className="text-sm text-muted-foreground mb-1 block">Email</label>
            <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full bg-secondary text-foreground rounded-md px-4 py-2.5 outline-none focus:ring-2 focus:ring-primary transition-shadow" placeholder="you@example.com" />
          </div>
          <div>
            <label htmlFor="password" className="text-sm text-muted-foreground mb-1 block">Password</label>
            <div className="relative">
              <input id="password" type={showPw ? "text" : "password"} value={password} onChange={(e) => setPassword(e.target.value)} className="w-full bg-secondary text-foreground rounded-md px-4 py-2.5 pr-10 outline-none focus:ring-2 focus:ring-primary transition-shadow" placeholder="••••••••" />
              <button type="button" onClick={() => setShowPw(!showPw)} className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground">
                {showPw ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
          </div>
          <button type="submit" disabled={loading} className="w-full bg-primary text-primary-foreground py-2.5 rounded-md font-semibold hover:opacity-90 transition-opacity disabled:opacity-50">
            {loading ? "Creating account..." : "Sign Up"}
          </button>
        </form>

        <p className="text-sm text-muted-foreground text-center mt-6">
          Already have an account? <Link to="/login" className="text-primary hover:underline">Sign In</Link>
        </p>
      </motion.div>
    </div>
  );
};

export default Signup;
