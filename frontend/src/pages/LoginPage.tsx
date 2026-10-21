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
  const [showCode, setShowCode] = useState(false);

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
    <div className="relative overflow-hidden min-h-[100dvh] flex items-center justify-center p-4 bg-gradient-to-br from-slate-900 via-emerald-950 to-slate-900">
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
            <div className="relative">
              <input
                type={showCode ? 'text' : 'password'}
                value={code}
                onChange={(e) => setCode(e.target.value)}
                placeholder="Access Code"
                aria-label="Access code"
                className="w-full pl-4 pr-12 py-3 sm:py-4 bg-slate-800/50 border border-slate-600 rounded-lg sm:rounded-xl text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-transparent transition-all text-base sm:text-lg"
                disabled={loading}
                autoFocus
                autoComplete="off"
                autoCapitalize="off"
                autoCorrect="off"
                spellCheck={false}
              />
              <button
                type="button"
                onClick={() => setShowCode((v) => !v)}
                // Keep focus (and the phone keyboard) in the input when toggling.
                onMouseDown={(e) => e.preventDefault()}
                aria-label={showCode ? 'Hide access code' : 'Show access code'}
                aria-pressed={showCode}
                className="absolute inset-y-0 right-0 flex items-center justify-center w-12 text-slate-400 hover:text-white focus:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500 rounded-r-lg sm:rounded-r-xl transition-colors"
              >
                {showCode ? (
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={1.8} viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M3.98 8.223A10.477 10.477 0 001.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.45 10.45 0 0112 4.5c4.756 0 8.773 3.162 10.065 7.498a10.523 10.523 0 01-4.293 5.774M6.228 6.228L3 3m3.228 3.228l3.65 3.65m7.894 7.894L21 21m-3.228-3.228l-3.65-3.65m0 0a3 3 0 10-4.243-4.243m4.242 4.242L9.88 9.88" />
                  </svg>
                ) : (
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={1.8} viewBox="0 0 24 24" aria-hidden="true">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
                    <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  </svg>
                )}
              </button>
            </div>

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