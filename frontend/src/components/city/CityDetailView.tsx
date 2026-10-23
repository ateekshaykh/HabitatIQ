import { Link, useLocation } from 'react-router-dom';
import ScoreGauge from './ScoreGauge';
import MetricsCard from './MetricsCard';
import ParameterBreakdown from './ParameterBreakdown';
import { toPercent } from '../../utils/scoreBand';
import { formatPopulation } from '../../utils/formatPopulation';
import type { CityDetail } from '../../types';

/** The full city page body (hero, metrics, breakdown, AI analysis). Also used by the landing page preview. */
const CityDetailView = ({ city }: { city: CityDetail }) => {
  // Links from chat pass where the visitor came from, so "back" returns there instead of always going to Compare.
  const fromChat = (useLocation().state as { from?: string } | null)?.from === '/chat';
  return (
    <div className="max-w-screen-xl mx-auto p-4 md:p-6 lg:p-8 animate-fade-in-up">
      {/* Hero Section */}
      <div className="glass-card p-5 md:p-8 mb-8 flex flex-col md:flex-row items-center justify-between gap-8 relative overflow-hidden">
        <div className="absolute -right-20 -top-20 w-64 h-64 bg-emerald-500/10 rounded-full blur-3xl"></div>
        
        <div className="z-10 text-center md:text-left">
          <Link to={fromChat ? '/chat' : '/compare'} className="text-sm font-medium text-emerald-700 dark:text-emerald-400 hover:underline mb-2 inline-block">
            &larr; {fromChat ? 'Back to Ask AI' : 'Back to Compare'}
          </Link>
          {/* Long names (Thiruvananthapuram) get a smaller phone size so they show in full instead of being clipped. */}
          <h1 className={`${city.name.length > 12 ? 'text-2xl' : 'text-3xl'} md:text-5xl font-bold text-slate-900 dark:text-white mb-2 [overflow-wrap:anywhere]`}>{city.name}</h1>
          <p className="text-xl text-slate-500 dark:text-slate-400 font-medium mb-4">{city.state}</p>
          {city.metrics.population != null && (
            <p className="text-sm text-slate-600 dark:text-slate-300 mb-2">
              Population{' '}
              <span className="font-semibold text-slate-800 dark:text-slate-100" title={city.metrics.population.toLocaleString('en-IN')}>
                {formatPopulation(city.metrics.population)}
              </span>{' '}
              <span className="text-slate-500 dark:text-slate-400">(2011 Census, municipal limits)</span>
            </p>
          )}
          <div className="flex items-center gap-2 justify-center md:justify-start text-sm text-slate-500 dark:text-slate-400">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"></path><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"></path></svg>
            {city.latitude}, {city.longitude}
          </div>
        </div>
        
        <div className="z-10 glass-subtle p-4 sm:p-6 rounded-3xl shadow-sm">
          <ScoreGauge score={city.metrics.livability_score} size={220} />
        </div>
      </div>

      {/* Metrics Grid */}
      <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">Livability Metrics</h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        <MetricsCard 
          label="Air Quality (AQI)" 
          value={city.metrics.aqi} 
          score={toPercent(city.score_breakdown.aqi_score, 30)} 
        />
        <MetricsCard 
          label="Crime Rate" 
          value={city.metrics.crime_rate} 
          unit="per 100k" 
          score={toPercent(city.score_breakdown.crime_score, 25)} 
        />
        <MetricsCard 
          label="Literacy Rate" 
          value={city.metrics.literacy_rate} 
          unit="%" 
          score={toPercent(city.score_breakdown.literacy_score, 20)} 
        />
        <MetricsCard 
          label="Average Temp" 
          value={city.metrics.avg_temperature} 
          unit="°C" 
          score={toPercent(city.score_breakdown.temperature_score, 15)} 
        />
        <MetricsCard 
          label="Population Density" 
          value={city.metrics.population_density.toLocaleString('en-IN')} 
          unit="people/km²" 
          score={toPercent(city.score_breakdown.density_score, 10)} 
        />
      </div>

      {/* Breakdown and AI Explanation */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 min-w-0">
          <ParameterBreakdown breakdown={city.score_breakdown} />
        </div>
        <div className="lg:col-span-1 min-w-0">
          <div className="glass-card p-6 h-full border-t-4 border-t-teal-500">
            <div className="flex items-center gap-3 mb-4">
              <div className="bg-teal-100 dark:bg-teal-900/50 p-2 rounded-lg text-teal-700 dark:text-teal-400">
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
              </div>
              <h3 className="text-xl font-bold text-slate-900 dark:text-white">AI Analysis</h3>
            </div>
            <div className="text-slate-600 dark:text-slate-300 leading-relaxed space-y-4 break-words">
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

export default CityDetailView;
