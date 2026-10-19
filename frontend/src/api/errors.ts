import axios from 'axios';

export const isRateLimited = (err: unknown): boolean =>
  axios.isAxiosError(err) && err.response?.status === 429;

/** Turns any thrown value from an API call into a message that is safe and useful to show users. */
export const getErrorMessage = (err: unknown, fallback: string): string => {
  if (axios.isAxiosError(err)) {
    if (!err.response) {
      return "Can't reach the server. Check your connection and try again.";
    }
    const { status } = err.response;
    const data: unknown = err.response.data;
    if (status === 429) return 'Too many requests. Please wait a moment and try again.';
    if (status === 401 || status === 403) return 'Your session has expired. Refresh the page and sign in again.';
    if (data && typeof data === 'object' && 'error' in data && typeof data.error === 'string') return data.error;
    if (status >= 500) return 'The server ran into a problem. Please try again shortly.';
  }
  return fallback;
};
