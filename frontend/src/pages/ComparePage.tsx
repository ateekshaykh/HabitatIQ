import { useState } from 'react';
import CitySelector from '../components/compare/CitySelector';
import ComparisonTable from '../components/compare/ComparisonTable';
import ComparisonChart from '../components/compare/ComparisonChart';
import AISummary from '../components/compare/AISummary';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import { compareCities } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { ComparisonResult } from '../types';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const ComparePage = () => {
  useDocumentTitle('Compare Cities');
  const [selectedCities, setSelectedCities] = useState<string[]>([]);
  const [comparisonData, setComparisonData] = useState<ComparisonResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCompare = async () => {
    if (selectedCities.length < 2) return;
    
    try {
      setLoading(true);
      setError(null);
      const data = await compareCities(selectedCities);
      setComparisonData(data);
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to compare cities'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-screen-xl mx-auto p-4 md:p-6 lg:p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">Compare Locations</h1>
        <p className="text-slate-600 dark:text-slate-400">Select 2 to 3 cities to compare their livability scores side-by-side.</p>
      </div>

      <div className="glass-card p-6 mb-8 flex flex-col md:flex-row gap-4 items-end z-20 relative">
        <div className="flex-grow w-full">
          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Select Cities (Min: 2, Max: 3)</label>
          <CitySelector selectedCities={selectedCities} onChange={setSelectedCities} />
        </div>
        <button
          onClick={handleCompare}
          disabled={selectedCities.length < 2 || loading}
          className="btn-primary w-full md:w-auto h-[54px] disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap"
        >
          {loading ? 'Comparing...' : 'Compare Selected'}
        </button>
      </div>

      {error && (
        <div className="bg-red-100 border-l-4 border-red-500 text-red-700 p-4 rounded mb-8" role="alert">
          <p className="font-bold">Error</p>
          <p>{error}</p>
        </div>
      )}

      {loading && (
        <div className="h-64 flex items-center justify-center">
          <LoadingSpinner />
        </div>
      )}

      {!loading && comparisonData && (
        <div className="space-y-8 animate-fade-in-up">
          <ComparisonTable cities={comparisonData.cities} />
          
          <div className="grid lg:grid-cols-2 gap-8">
            <ComparisonChart cities={comparisonData.cities} />
            <AISummary summary={comparisonData.ai_summary} />
          </div>
        </div>
      )}

      {!loading && !comparisonData && selectedCities.length < 2 && (
        <div className="glass-card p-12 text-center text-slate-500 dark:text-slate-400">
          <svg className="w-16 h-16 mx-auto mb-4 text-slate-300 dark:text-slate-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path>
          </svg>
          <p className="text-lg">Select at least 2 cities above to view comparison data.</p>
        </div>
      )}
    </div>
  );
};

export default ComparePage;
