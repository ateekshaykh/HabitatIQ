import { useState } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';
import { verifyAccessCode, setToken } from '../api/client';
import { getErrorMessage, isRateLimited } from '../api/errors';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const LoginPage = () => {
  useDocumentTitle('Access code');
  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const result = await verifyAccessCode(code);
      if (result.valid && result.token) {
        setToken(result.token);
        window.location.reload();
      } else {
        setError(result.message || 'Invalid access code');
      }
    } catch (err: unknown) {
      if (isRateLimited(err)) {
        setError('Too many attempts. Please wait a minute and try again.');
      } else if (axios.isAxiosError(err) && err.response?.status === 401) {
        setError((err.response.data as { message?: string } | undefined)?.message || 'Invalid access code');
      } else {
        setError(getErrorMessage(err, 'Failed to verify code. Please try again.'));
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gradient-to-br from-slate-900 via-emerald-950 to-slate-900">
      {/* Background effects - smaller on mobile */}
      <div className="absolute top-[10%] -left-16 w-48 h-48 md:w-96 md:h-96 bg-emerald-500/20 rounded-full mix-blend-multiply filter blur-3xl"></div>
      <div className="absolute bottom-[10%] -right-16 w-48 h-48 md:w-96 md:h-96 bg-teal-500/20 rounded-full mix-blend-multiply filter blur-3xl"></div>
      
      <div className="relative z-10 w-full max-w-sm sm:max-w-md">
        <div className="bg-slate-800/80 backdrop-blur-xl rounded-2xl border border-slate-700/50 shadow-lg p-6 sm:p-8">
          <div className="text-center mb-6 sm:mb-8">
            <h1 className="text-2xl sm:text-3xl font-bold text-white mb-2">HabitatIQ</h1>
            <p className="text-slate-400 text-sm sm:text-base">Enter access code to continue</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <input
              type="password"
              value={code}
              onChange={(e) => setCode(e.target.value)}
              placeholder="Access Code"
              className="w-full px-4 py-3 sm:py-4 bg-slate-800/50 border border-slate-600 rounded-lg sm:rounded-xl text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-transparent transition-all text-base sm:text-lg"
              disabled={loading}
              autoFocus
              autoComplete="off"
            />

            {error && (
              <div className="p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm text-center">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading || !code.trim()}
              className="w-full py-3 sm:py-4 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-semibold rounded-lg sm:rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center text-base sm:text-lg"
            >
              {loading ? (
                <svg className="animate-spin h-5 w-5 sm:h-6 sm:w-6" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
              ) : (
                'Enter'
              )}
            </button>
          </form>
        </div>

        <p className="text-center mt-6">
          <Link to="/" className="text-sm text-slate-400 hover:text-white transition-colors">&larr; Back to home</Link>
        </p>
        <p className="text-center mt-3 text-xs text-slate-500 space-x-3">
          <Link to="/privacy" className="hover:text-slate-300 underline">Privacy Policy</Link>
          <Link to="/contact" className="hover:text-slate-300 underline">Contact</Link>
        </p>
        <p className="text-center text-slate-500 text-xs sm:text-sm mt-3">
          © 2026 HabitatIQ™
        </p>
      </div>
    </div>
  );
};

export default LoginPage;