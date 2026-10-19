import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import ScoreGauge from '../components/city/ScoreGauge';
import MetricsCard from '../components/city/MetricsCard';
import ParameterBreakdown from '../components/city/ParameterBreakdown';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import { fetchCityDetail } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { CityDetail } from '../types';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const CityDetailPage = () => {
  const { cityName } = useParams<{ cityName: string }>();
  const [city, setCity] = useState<CityDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useDocumentTitle(error ? 'City not found' : city?.name ?? 'City details');

  useEffect(() => {
    const loadCity = async () => {
      if (!cityName) return;
      try {
        setLoading(true);
        const data = await fetchCityDetail(cityName);
        setCity(data);
      } catch (err: unknown) {
        setError(getErrorMessage(err, 'Failed to load city details'));
      } finally {
        setLoading(false);
      }
    };
    
    loadCity();
  }, [cityName]);

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center"><LoadingSpinner /></div>;
  }

  if (error || !city) {
    return (
      <div className="min-h-screen flex items-center justify-center p-4">
        <div className="glass-card p-8 max-w-md w-full text-center">
          <div className="w-16 h-16 mx-auto bg-red-100 text-red-500 rounded-full flex items-center justify-center mb-4">
            <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>
          </div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white mb-2">City Not Found</h2>
          <p className="text-slate-600 dark:text-slate-400 mb-6">{error || 'Could not find data for this city.'}</p>
          <Link to="/app" className="btn-primary inline-block">Back to Dashboard</Link>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-screen-xl mx-auto p-4 md:p-6 lg:p-8 animate-fade-in-up">
      {/* Hero Section */}
      <div className="glass-card p-8 mb-8 flex flex-col md:flex-row items-center justify-between gap-8 relative overflow-hidden">
        <div className="absolute -right-20 -top-20 w-64 h-64 bg-emerald-500/10 rounded-full blur-3xl"></div>
        
        <div className="z-10 text-center md:text-left">
          <Link to="/compare" className="text-sm font-medium text-emerald-700 dark:text-emerald-400 hover:underline mb-2 inline-block">
            &larr; Back to Compare
          </Link>
          <h1 className="text-4xl md:text-5xl font-bold text-slate-900 dark:text-white mb-2">{city.name}</h1>
          <p className="text-xl text-slate-500 dark:text-slate-400 font-medium mb-4">{city.state}</p>
          <div className="flex items-center gap-2 justify-center md:justify-start text-sm text-slate-500 dark:text-slate-400">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"></path><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"></path></svg>
            {city.latitude}, {city.longitude}
          </div>
        </div>
        
        <div className="z-10 glass-subtle p-6 rounded-3xl shadow-sm">
          <ScoreGauge score={city.metrics.livability_score} size={220} />
        </div>
      </div>

      {/* Metrics Grid */}
      <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">Livability Metrics</h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        <MetricsCard 
          label="Air Quality (AQI)" 
          value={city.metrics.aqi} 
          score={city.score_breakdown.aqi_score} 
        />
        <MetricsCard 
          label="Crime Rate" 
          value={city.metrics.crime_rate} 
          unit="per 100k" 
          score={city.score_breakdown.crime_score} 
        />
        <MetricsCard 
          label="Literacy Rate" 
          value={city.metrics.literacy_rate} 
          unit="%" 
          score={city.score_breakdown.literacy_score} 
        />
        <MetricsCard 
          label="Average Temp" 
          value={city.metrics.avg_temperature} 
          unit="°C" 
          score={city.score_breakdown.temperature_score} 
        />
        <MetricsCard 
          label="Population Density" 
          value={city.metrics.population_density} 
          unit="people/km²" 
          score={city.score_breakdown.density_score} 
        />
      </div>

      {/* Breakdown and AI Explanation */}
      <div className="grid lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2">
          <ParameterBreakdown breakdown={city.score_breakdown} />
        </div>
        <div className="lg:col-span-1">
          <div className="glass-card p-6 h-full border-t-4 border-t-teal-500">
            <div className="flex items-center gap-3 mb-4">
              <div className="bg-teal-100 dark:bg-teal-900/50 p-2 rounded-lg text-teal-700 dark:text-teal-400">
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
              </div>
              <h3 className="text-xl font-bold text-slate-900 dark:text-white">AI Analysis</h3>
            </div>
            <div className="text-slate-600 dark:text-slate-300 leading-relaxed space-y-4">
              <p>{city.ai_explanation}</p>
              
              <div className="mt-6 pt-4 border-t border-slate-200 dark:border-slate-700">
                <h4 className="font-semibold text-slate-800 dark:text-slate-200 mb-2">Want to know more?</h4>
                <Link to="/chat" className="text-sm text-emerald-700 dark:text-emerald-400 font-medium hover:underline flex items-center">
                  Ask HabitatIQ about {city.name}
                  <svg className="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5l7 7-7 7"></path></svg>
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CityDetailPage;
