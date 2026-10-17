import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { useState, useEffect } from 'react';
import Navbar from './components/layout/Navbar';
import Footer from './components/layout/Footer';
import LandingPage from './pages/LandingPage';
import HomePage from './pages/HomePage';
import ComparePage from './pages/ComparePage';
import ChatPage from './pages/ChatPage';
import CityDetailPage from './pages/CityDetailPage';
import LoginPage from './pages/LoginPage';
import { checkAuthRequired } from './api/client';

function App() {
  const [needsAuth, setNeedsAuth] = useState<boolean | null>(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    // Check localStorage first (instant, no network call)
    const storedAuth = localStorage.getItem('habitatiq_auth');
    const hasStoredAuth = storedAuth === 'true';
    
    // Check if auth might be required from localStorage
    // If no stored auth, we need to check with backend
    if (!hasStoredAuth) {
      // Do async check in background - don't block UI
      checkAuthRequired()
        .then(({ required }) => {
          setNeedsAuth(required);
          if (!required) {
            // No auth needed, allow access
            localStorage.setItem('habitatiq_auth', 'true');
          }
        })
        .catch(() => {
          // If API fails, fail open - allow access
          setNeedsAuth(false);
          localStorage.setItem('habitatiq_auth', 'true');
        });
    } else {
      // User has stored auth, check if backend requires auth
      checkAuthRequired()
        .then(({ required }) => {
          setNeedsAuth(required);
          setIsAuthenticated(true);
        })
        .catch(() => {
          setNeedsAuth(false);
          setIsAuthenticated(true);
        });
    }
  }, []);

  // Initial render - show app immediately, check auth in background
  // If we know auth is required and user isn't authenticated, show login
  if (needsAuth === true && !isAuthenticated) {
    return <LoginPage />;
  }

  // While checking auth in background, show the app
  // (fail open - show app until we know auth is required)
  return (
    <Router>
      <div className="flex flex-col min-h-screen bg-slate-50 dark:bg-slate-900 transition-colors duration-300">
        <Navbar />
        <main className="flex-grow pt-16">
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/app" element={<HomePage />} />
            <Route path="/compare" element={<ComparePage />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/city/:cityName" element={<CityDetailPage />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </Router>
  );
}

export default App;
