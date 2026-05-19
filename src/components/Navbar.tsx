import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Search, Menu, X, User, LogOut, Film, Loader2 } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

const Navbar = () => {
  const [menuOpen, setMenuOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [autocompleteResults, setAutocompleteResults] = useState<{ id: number, title: string }[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const navigate = useNavigate();

  const user = localStorage.getItem("user") ? JSON.parse(localStorage.getItem("user")!) : null;

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
      setSearchQuery("");
      setSearchOpen(false);
      setAutocompleteResults([]);
    }
  };

  const handleSearchChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = e.target.value;
    setSearchQuery(val);

    if (val.length >= 2) {
      setIsSearching(true);
      try {
        const res = await fetch(`http://127.0.0.1:5000/autocomplete?q=${encodeURIComponent(val)}`);
        const data = await res.json();
        setAutocompleteResults(data);
      } catch (err) {
        console.error("Autocomplete error:", err);
      } finally {
        setIsSearching(false);
      }
    } else {
      setAutocompleteResults([]);
      setIsSearching(false);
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
                <div className="relative">
                  <motion.input
                    initial={{ width: 0, opacity: 0 }}
                    animate={{ width: 240, opacity: 1 }}
                    exit={{ width: 0, opacity: 0 }}
                    type="text"
                    value={searchQuery}
                    onChange={handleSearchChange}
                    placeholder="Search movies..."
                    className="bg-secondary text-foreground text-sm rounded-md pl-3 pr-8 py-1.5 outline-none focus:ring-1 focus:ring-primary"
                    autoFocus
                  />
                  {searchQuery.length >= 2 && (
                    <div className="absolute top-full right-0 w-[280px] mt-3 bg-background/95 backdrop-blur-xl border border-white/10 rounded-xl overflow-hidden z-50 shadow-2xl py-2">
                      {isSearching ? (
                        <div className="px-4 py-4 text-sm text-muted-foreground flex items-center justify-center">
                          <Loader2 className="animate-spin mr-2" size={16} />
                          <span>Searching...</span>
                        </div>
                      ) : autocompleteResults.length > 0 ? (
                        <div className="flex flex-col">
                          {autocompleteResults.map(item => (
                            <div
                              key={item.id}
                              className="px-4 py-2.5 text-sm text-foreground hover:bg-primary/20 cursor-pointer transition-all flex items-center gap-3 border-l-2 border-transparent hover:border-primary"
                              onClick={() => {
                                setSearchQuery("");
                                setAutocompleteResults([]);
                                setSearchOpen(false);
                                navigate(`/search?q=${encodeURIComponent(item.title)}`);
                              }}
                            >
                              <Film size={16} className="text-primary/70 shrink-0" />
                              <span className="truncate">{item.title}</span>
                            </div>
                          ))}
                          <div className="border-t border-white/10 mt-1 pt-1">
                            <button
                              type="button"
                              onClick={() => {
                                navigate(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
                                setSearchQuery("");
                                setSearchOpen(false);
                                setAutocompleteResults([]);
                              }}
                              className="w-full px-4 py-2 text-xs text-center text-primary/80 hover:text-primary transition-colors font-medium"
                            >
                              See all results for "{searchQuery}"
                            </button>
                          </div>
                        </div>
                      ) : (
                        <div className="px-4 py-4 text-sm text-muted-foreground text-center flex flex-col items-center gap-2">
                          <Search size={20} className="text-white/20" />
                          <span>No movies found for "{searchQuery}"</span>
                        </div>
                      )}
                    </div>
                  )}
                </div>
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
