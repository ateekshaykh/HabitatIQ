import { Component, type ErrorInfo, type ReactNode } from 'react';
import * as Sentry from '@sentry/react';

interface Props {
  children: ReactNode;
}

interface State {
  failed: boolean;
}

// A tab left open across a deploy asks for a chunk that no longer exists. That is expected, not a bug, so it is
// not reported.
const isStaleChunkError = (error: Error) =>
  /dynamically imported module|Importing a module script failed|ChunkLoadError/i.test(`${error.name} ${error.message}`);

/**
 * Catches render and lazy-chunk errors. After a new deploy, a tab that is still open can request a
 * chunk that no longer exists; reloading fetches the new build.
 */
class ErrorBoundary extends Component<Props, State> {
  state: State = { failed: false };

  static getDerivedStateFromError(): State {
    return { failed: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    if (isStaleChunkError(error)) return;
    Sentry.captureException(error, { contexts: { react: { componentStack: info.componentStack } } });
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div className="min-h-[60vh] flex items-center justify-center p-4">
        <div className="glass-card p-8 max-w-md w-full text-center" role="alert">
          <h1 className="text-xl font-bold text-slate-900 dark:text-white mb-2">This page failed to load</h1>
          <p className="text-slate-600 dark:text-slate-400 mb-6">
            The app may have been updated or your connection dropped. Reloading usually fixes it.
          </p>
          <button type="button" onClick={() => window.location.reload()} className="btn-primary">
            Reload page
          </button>
        </div>
      </div>
    );
  }
}

export default ErrorBoundary;
