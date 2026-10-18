import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import { useState, useEffect } from 'react';
import Navbar from './components/layout/Navbar';
import Footer from './components/layout/Footer';
import LandingPage from './pages/LandingPage';
import HomePage from './pages/HomePage';
import ComparePage from './pages/ComparePage';
import ChatPage from './pages/ChatPage';
import CityDetailPage from './pages/CityDetailPage';
import NotFoundPage from './pages/NotFoundPage';
import LoginPage from './pages/LoginPage';
import LoadingSpinner from './components/shared/LoadingSpinner';
import { checkAuthRequired, getToken } from './api/client';

// The landing page is public; every other route requires the access code when one is configured.
function AppRoutes({ needsAuth }: { needsAuth: boolean | null }) {
  const { pathname } = useLocation();
  const hasToken = !!getToken();
  const locked = needsAuth === true && !hasToken;
  // Until the check returns, only a stored token is trusted to show protected content.
  const unknown = needsAuth === null && !hasToken;
  const isPublic = pathname === '/';

  if (!isPublic && locked) {
    return <LoginPage />;
  }

  return (
    <div className="flex flex-col min-h-screen">
      <Navbar showLinks={hasToken || needsAuth === false} />
      <main className="flex-grow pt-16">
        {!isPublic && unknown ? (
          <div className="min-h-[60vh] flex items-center justify-center">
            <LoadingSpinner />
          </div>
        ) : (
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/app" element={<HomePage />} />
            <Route path="/compare" element={<ComparePage />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/city/:cityName" element={<CityDetailPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        )}
      </main>
      <Footer />
    </div>
  );
}

function App() {
  const [needsAuth, setNeedsAuth] = useState<boolean | null>(null);

  useEffect(() => {
    checkAuthRequired()
      .then(({ required }) => setNeedsAuth(required))
      // If the API is unreachable, fail open: the backend still enforces access on data requests.
      .catch(() => setNeedsAuth(false));
  }, []);

  return (
    <Router>
      <AppRoutes needsAuth={needsAuth} />
    </Router>
  );
}

export default App;
