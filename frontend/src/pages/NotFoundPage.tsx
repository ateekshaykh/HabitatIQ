import { Link } from 'react-router-dom';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const NotFoundPage = () => {
  useDocumentTitle('Page not found');

  return (
    <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center p-4">
      <div className="glass-card p-8 md:p-12 max-w-md w-full text-center">
        <p className="text-6xl font-extrabold gradient-text mb-4">404</p>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white mb-2">Page not found</h1>
        <p className="text-slate-600 dark:text-slate-400 mb-8">
          The page you are looking for doesn't exist or may have moved.
        </p>
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Link to="/" className="btn-primary inline-block">Back to Home</Link>
          <Link
            to="/app"
            className="px-6 py-3 rounded-xl font-semibold glass-subtle text-slate-700 dark:text-slate-200 hover:bg-white/50 dark:hover:bg-white/10 transition-colors"
          >
            Open Dashboard
          </Link>
        </div>
      </div>
    </div>
  );
};

export default NotFoundPage;
