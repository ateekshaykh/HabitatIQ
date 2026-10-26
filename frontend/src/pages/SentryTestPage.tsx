import { useEffect } from 'react'

// TEMPORARY: throws an uncaught error from app code so Sentry can show readable source frames. Removed in the next commit.
function triggerSentryTestError() {
  throw new Error('Sentry production verification error (frontend)')
}

export default function SentryTestPage() {
  useEffect(() => {
    const id = window.setTimeout(triggerSentryTestError, 0)
    return () => window.clearTimeout(id)
  }, [])
  return <p className="p-8">Sentry test error sent.</p>
}
