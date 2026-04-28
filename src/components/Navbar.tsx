import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Search, Menu, X, User, LogOut } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

const Navbar = () => {
  const [menuOpen, setMenuOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const navigate = useNavigate();

  const user = localStorage.getItem("user") ? JSON.parse(localStorage.getItem("user")!) : null;

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
      setSearchQuery("");
      setSearchOpen(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("user");
    navigate("/");
    window.location.reload();
  };

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 glass">
      <div className="container mx-auto flex items-center justify-between h-16 px-4">
        <Link to="/" className="font-display text-2xl md:text-3xl text-primary tracking-wider">
          CINEMATCH
        </Link>

        {/* Desktop Nav */}
        <div className="hidden md:flex items-center gap-6">
          <Link to="/" className="text-sm font-medium text-foreground/80 hover:text-foreground transition-colors">Home</Link>
          <Link to="/search" className="text-sm font-medium text-foreground/80 hover:text-foreground transition-colors">Browse</Link>
          
          <form onSubmit={handleSearch} className="relative">
            <AnimatePresence>
              {searchOpen && (
                <motion.input
                  initial={{ width: 0, opacity: 0 }}
                  animate={{ width: 200, opacity: 1 }}
                  exit={{ width: 0, opacity: 0 }}
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search movies..."
                  className="bg-secondary text-foreground text-sm rounded-md pl-3 pr-8 py-1.5 outline-none focus:ring-1 focus:ring-primary"
                  autoFocus
                />
              )}
            </AnimatePresence>
            <button type="button" onClick={() => setSearchOpen(!searchOpen)} className="text-foreground/70 hover:text-foreground transition-colors absolute right-0 top-1/2 -translate-y-1/2">
              <Search size={18} />
            </button>
          </form>

          {user ? (
            <div className="flex items-center gap-3">
              <span className="text-sm text-muted-foreground">{user.name}</span>
              <button onClick={handleLogout} className="text-foreground/70 hover:text-primary transition-colors">
                <LogOut size={18} />
              </button>
            </div>
          ) : (
            <Link to="/login" className="flex items-center gap-1.5 text-sm font-medium bg-primary text-primary-foreground px-4 py-1.5 rounded-md hover:opacity-90 transition-opacity">
              <User size={16} /> Sign In
            </Link>
          )}
        </div>

        {/* Mobile Menu Toggle */}
        <button className="md:hidden text-foreground" onClick={() => setMenuOpen(!menuOpen)}>
          {menuOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </div>

      {/* Mobile Menu */}
      <AnimatePresence>
        {menuOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="md:hidden glass overflow-hidden"
          >
            <div className="flex flex-col gap-4 p-4">
              <form onSubmit={handleSearch} className="flex">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search movies..."
                  className="flex-1 bg-secondary text-foreground text-sm rounded-l-md px-3 py-2 outline-none"
                />
                <button type="submit" className="bg-primary text-primary-foreground px-3 rounded-r-md">
                  <Search size={16} />
                </button>
              </form>
              <Link to="/" onClick={() => setMenuOpen(false)} className="text-foreground/80 hover:text-foreground">Home</Link>
              <Link to="/search" onClick={() => setMenuOpen(false)} className="text-foreground/80 hover:text-foreground">Browse</Link>
              {user ? (
                <button onClick={handleLogout} className="text-left text-foreground/80 hover:text-primary">Logout</button>
              ) : (
                <Link to="/login" onClick={() => setMenuOpen(false)} className="text-primary font-medium">Sign In</Link>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </nav>
  );
};

export default Navbar;
