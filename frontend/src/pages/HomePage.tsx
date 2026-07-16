import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { fetchCityCount } from '../api/client';

const HomePage = () => {
  const [cityCount, setCityCount] = useState<number>(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadCityCount = async () => {
      try {
        const count = await fetchCityCount();
        setCityCount(count);
      } catch (error) {
        console.error('Failed to load city count:', error);
        setCityCount(0);
      } finally {
        setLoading(false);
      }
    };
    loadCityCount();
  }, []);

  return (
    <div className="relative min-h-[calc(100vh-4rem)] flex flex-col items-center justify-center overflow-hidden">
      {/* Background gradients */}
      <div className="absolute top-0 -left-40 w-96 h-96 bg-indigo-500/30 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob"></div>
      <div className="absolute top-0 -right-40 w-96 h-96 bg-purple-500/30 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob animation-delay-2000"></div>
      <div className="absolute -bottom-40 left-20 w-96 h-96 bg-pink-500/30 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob animation-delay-4000"></div>

      <div className="relative z-10 text-center px-4 max-w-5xl mx-auto mt-10">
        <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight mb-6 text-slate-900 dark:text-white">
          Discover Your Perfect <span className="gradient-text block mt-2">Indian City</span>
        </h1>
        <p className="text-xl text-slate-600 dark:text-slate-300 mb-12 max-w-2xl mx-auto leading-relaxed">
          HabitatIQ is an AI-powered decision support system that helps you evaluate and compare locations across India based on air quality, safety, climate, and more.
        </p>

        <div className="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto mb-16">
          <div className="glass-card p-8 text-left group hover:scale-[1.02] transition-transform duration-300">
            <div className="w-12 h-12 bg-indigo-100 dark:bg-indigo-900/50 rounded-xl flex items-center justify-center mb-6 text-indigo-600 dark:text-indigo-400 group-hover:scale-110 transition-transform">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path></svg>
            </div>
            <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-3">Compare Locations</h2>
            <p className="text-slate-600 dark:text-slate-400 mb-6 line-clamp-2">
              Side-by-side comparison of multiple cities across 5 key parameters with AI-generated summaries.
            </p>
            <Link to="/compare" className="inline-flex items-center text-indigo-600 dark:text-indigo-400 font-semibold hover:text-indigo-700 dark:hover:text-indigo-300">
              Start Comparing
              <svg className="w-4 h-4 ml-2 group-hover:translate-x-2 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M14 5l7 7m0 0l-7 7m7-7H3"></path></svg>
            </Link>
          </div>

          <div className="glass-card p-8 text-left group hover:scale-[1.02] transition-transform duration-300">
            <div className="w-12 h-12 bg-purple-100 dark:bg-purple-900/50 rounded-xl flex items-center justify-center mb-6 text-purple-600 dark:text-purple-400 group-hover:scale-110 transition-transform">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path></svg>
            </div>
            <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-3">Ask HabitatIQ</h2>
            <p className="text-slate-600 dark:text-slate-400 mb-6 line-clamp-2">
              Get personalized city recommendations and insights through a conversational AI assistant.
            </p>
            <Link to="/chat" className="inline-flex items-center text-purple-600 dark:text-purple-400 font-semibold hover:text-purple-700 dark:hover:text-purple-300">
              Start Chatting
              <svg className="w-4 h-4 ml-2 group-hover:translate-x-2 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M14 5l7 7m0 0l-7 7m7-7H3"></path></svg>
            </Link>
          </div>
        </div>

        <div className="inline-flex items-center bg-white/60 dark:bg-slate-800/60 backdrop-blur-sm rounded-full px-6 py-3 border border-slate-200 dark:border-slate-700 shadow-sm text-sm font-medium text-slate-600 dark:text-slate-300">
          <span className="flex h-2 w-2 relative mr-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
          </span>
          {loading ? 'Loading...' : cityCount > 0 ? `Analyzing ${cityCount} major Indian cities across 5 livability parameters` : 'Analyzing cities across 5 livability parameters'}
        </div>
      </div>
    </div>
  );
};

export default HomePage;
