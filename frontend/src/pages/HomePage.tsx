import { useEffect } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { citiesQuery, useCityCount } from '../hooks/useCities';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const HomePage = () => {
  useDocumentTitle('Dashboard');
  const queryClient = useQueryClient();
  const { data, isFetching, isError, refetch } = useCityCount();
  const cityCount = data ?? 0;
  const loading = isFetching && data === undefined;
  const failed = isError && !isFetching;

  // Compare is the usual next step, so warm its city list while the user reads the dashboard.
  useEffect(() => {
    queryClient.prefetchQuery(citiesQuery());
  }, [queryClient]);

  return (
    <div className="relative min-h-[calc(100vh-4rem)] flex flex-col items-center justify-center overflow-hidden">
      {/* Background gradients */}
      <div className="absolute top-0 -left-40 w-96 h-96 bg-emerald-500/30 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob"></div>
      <div className="absolute top-0 -right-40 w-96 h-96 bg-teal-500/30 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob animation-delay-2000"></div>
      <div className="absolute -bottom-40 left-20 w-96 h-96 bg-green-500/30 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob animation-delay-4000"></div>

      <div className="relative z-10 text-center px-4 max-w-5xl mx-auto mt-10">
        <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight mb-6 text-slate-900 dark:text-white">
          Discover Your Perfect <span className="gradient-text block mt-2">Indian City</span>
        </h1>
        <p className="text-xl text-slate-600 dark:text-slate-300 mb-12 max-w-2xl mx-auto leading-relaxed">
          HabitatIQ is an AI-powered decision support system that helps you evaluate and compare locations across India based on air quality, safety, climate, and more.
        </p>

        <div className="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto mb-16">
          <div className="glass-card p-8 text-left group hover:scale-[1.02] transition-transform duration-300">
            <div className="w-12 h-12 bg-emerald-100 dark:bg-emerald-900/50 rounded-xl flex items-center justify-center mb-6 text-emerald-700 dark:text-emerald-400 group-hover:scale-110 transition-transform">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path></svg>
            </div>
            <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-3">Compare Locations</h2>
            <p className="text-slate-600 dark:text-slate-400 mb-6 line-clamp-2">
              Side-by-side comparison of multiple cities across 5 key parameters with AI-generated summaries.
            </p>
            <Link to="/compare" className="inline-flex items-center text-emerald-700 dark:text-emerald-400 font-semibold hover:text-emerald-800 dark:hover:text-emerald-300">
              Start Comparing
              <svg className="w-4 h-4 ml-2 group-hover:translate-x-2 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M14 5l7 7m0 0l-7 7m7-7H3"></path></svg>
            </Link>
          </div>

          <div className="glass-card p-8 text-left group hover:scale-[1.02] transition-transform duration-300">
            <div className="w-12 h-12 bg-teal-100 dark:bg-teal-900/50 rounded-xl flex items-center justify-center mb-6 text-teal-700 dark:text-teal-400 group-hover:scale-110 transition-transform">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path></svg>
            </div>
            <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-3">Ask HabitatIQ</h2>
            <p className="text-slate-600 dark:text-slate-400 mb-6 line-clamp-2">
              Get personalized city recommendations and insights through a conversational AI assistant.
            </p>
            <Link to="/chat" className="inline-flex items-center text-teal-700 dark:text-teal-400 font-semibold hover:text-teal-800 dark:hover:text-teal-300">
              Start Chatting
              <svg className="w-4 h-4 ml-2 group-hover:translate-x-2 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M14 5l7 7m0 0l-7 7m7-7H3"></path></svg>
            </Link>
          </div>
        </div>

        <div className="inline-flex items-start justify-center glass rounded-3xl sm:rounded-full px-6 py-3 text-sm font-medium text-slate-600 dark:text-slate-300" role="status">
          <span className="flex h-2 w-2 relative mr-3 mt-1.5 shrink-0">
            {!failed && <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>}
            <span className={`relative inline-flex rounded-full h-2 w-2 ${failed ? 'bg-amber-500' : 'bg-emerald-500'}`}></span>
          </span>
          <span className="text-center">
          {loading ? (
            'Loading...'
          ) : failed ? (
            <>
              Couldn&apos;t reach the server.
              <button type="button" onClick={() => refetch()} className="ml-2 font-semibold underline text-emerald-700 dark:text-emerald-400">
                Retry
              </button>
            </>
          ) : cityCount > 0 ? (
            `Analyzing ${cityCount} major Indian cities across 5 livability parameters`
          ) : (
            'Analyzing cities across 5 livability parameters'
          )}
          </span>
        </div>
      </div>
    </div>
  );
};

export default HomePage;
