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
import LoadingSpinner from './components/shared/LoadingSpinner';
import { checkAuthRequired, getToken } from './api/client';

function App() {
  const [needsAuth, setNeedsAuth] = useState<boolean | null>(null);
  const hasToken = !!getToken();

  useEffect(() => {
    checkAuthRequired()
      .then(({ required }) => setNeedsAuth(required))
      // If the API is unreachable, fail open: the backend still enforces access on data requests.
      .catch(() => setNeedsAuth(false));
  }, []);

  // With a stored token, render straight away (a rejected token triggers logout in the API client).
  // Without one, wait for the check so protected content never flashes before the login page.
  if (!hasToken && needsAuth === null) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 dark:bg-slate-900">
        <LoadingSpinner />
      </div>
    );
  }

  if (needsAuth === true && !hasToken) {
    return <LoginPage />;
  }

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
