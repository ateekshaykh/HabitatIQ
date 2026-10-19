import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import { Suspense, useState, useEffect } from 'react';
import Navbar from './components/layout/Navbar';
import Footer from './components/layout/Footer';
import LandingPage from './pages/LandingPage';
import {
  HomePage,
  ComparePage,
  ChatPage,
  CityDetailPage,
  NotFoundPage,
  LoginPage,
} from './pages/lazyPages';
import ErrorBoundary from './components/shared/ErrorBoundary';
import LoadingSpinner from './components/shared/LoadingSpinner';
import { checkAuthRequired, clearToken } from './api/client';

type AuthState = { required: boolean; authenticated: boolean };

// The landing page is public; every other route requires the access code when one is configured.
function AppRoutes({ auth }: { auth: AuthState | null }) {
  const { pathname } = useLocation();
  const isPublic = pathname === '/';
  // Protected pages wait for the server to confirm the stored token, so a stale token never flashes the app.
  const checking = auth === null;
  const locked = auth !== null && !auth.authenticated;

  if (!isPublic && locked) {
    return (
      <ErrorBoundary>
        <Suspense fallback={<div className="min-h-screen flex items-center justify-center"><LoadingSpinner /></div>}>
          <LoginPage />
        </Suspense>
      </ErrorBoundary>
    );
  }

  return (
    <div className="flex flex-col min-h-screen">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-[60] bg-white dark:bg-slate-900 shadow-lg px-4 py-2 rounded-lg text-sm font-semibold text-emerald-800 dark:text-emerald-300 focus:outline-none focus:ring-2 focus:ring-emerald-500"
      >
        Skip to main content
      </a>
      <Navbar showLinks={auth?.authenticated ?? false} />
      <main id="main-content" tabIndex={-1} className="flex-grow pt-16 focus:outline-none">
        {!isPublic && checking ? (
          <div className="min-h-[60vh] flex items-center justify-center">
            <LoadingSpinner />
          </div>
        ) : (
          <ErrorBoundary key={pathname}>
            <Suspense fallback={<div className="min-h-[60vh] flex items-center justify-center"><LoadingSpinner /></div>}>
              <Routes>
                <Route path="/" element={<LandingPage />} />
                <Route path="/app" element={<HomePage />} />
                <Route path="/compare" element={<ComparePage />} />
                <Route path="/chat" element={<ChatPage />} />
                <Route path="/city/:cityName" element={<CityDetailPage />} />
                <Route path="*" element={<NotFoundPage />} />
              </Routes>
            </Suspense>
          </ErrorBoundary>
        )}
      </main>
      <Footer />
    </div>
  );
}

function App() {
  const [auth, setAuth] = useState<AuthState | null>(null);

  useEffect(() => {
    checkAuthRequired()
      .then((result) => {
        if (result.required && !result.authenticated) clearToken();
        setAuth(result);
      })
      // If the API is unreachable, fail open: the backend still enforces access on data requests.
      .catch(() => setAuth({ required: false, authenticated: true }));
  }, []);

  return (
    <Router>
      <AppRoutes auth={auth} />
    </Router>
  );
}

export default App;
