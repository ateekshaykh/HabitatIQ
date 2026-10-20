import { useParams, Link } from 'react-router-dom';
import CityDetailView from '../components/city/CityDetailView';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import { useCityDetail } from '../hooks/useCities';
import { getErrorMessage } from '../api/errors';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const CityDetailPage = () => {
  const { cityName } = useParams<{ cityName: string }>();
  const { data: city, isPending: loading, error: queryError } = useCityDetail(cityName);
  const error = queryError ? getErrorMessage(queryError, 'Failed to load city details') : null;

  useDocumentTitle(error ? 'City not found' : city?.name ?? 'City details');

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

  return <CityDetailView city={city} />;
};

export default CityDetailPage;
