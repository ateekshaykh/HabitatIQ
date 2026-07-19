import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { useState, useEffect } from 'react';
import Navbar from './components/layout/Navbar';
import Footer from './components/layout/Footer';
import HomePage from './pages/HomePage';
import ComparePage from './pages/ComparePage';
import ChatPage from './pages/ChatPage';
import CityDetailPage from './pages/CityDetailPage';
import LoginPage from './pages/LoginPage';
import { checkAuthRequired } from './api/client';

function App() {
  const [authChecked, setAuthChecked] = useState(false);
  const [needsAuth, setNeedsAuth] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    const checkAuth = async () => {
      try {
        const { required } = await checkAuthRequired();
        
        if (required) {
          setNeedsAuth(true);
          // Check if user is already authenticated
          const auth = localStorage.getItem('habitatiq_auth');
          if (auth === 'true') {
            setIsAuthenticated(true);
          }
        }
        // If not required, allow access (no code set on backend)
      } catch (err) {
        // If API fails, assume no auth required (fail open)
        console.error('Auth check failed:', err);
      } finally {
        setAuthChecked(true);
      }
    };

    checkAuth();
  }, []);

  // Show loading while checking auth
  if (!authChecked) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-900">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-600"></div>
      </div>
    );
  }

  // Show login if auth is required but not authenticated
  if (needsAuth && !isAuthenticated) {
    return <LoginPage />;
  }

  return (
    <Router>
      <div className="flex flex-col min-h-screen bg-slate-50 dark:bg-slate-900 transition-colors duration-300">
        <Navbar />
        <main className="flex-grow pt-16">
          <Routes>
            <Route path="/" element={<HomePage />} />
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
