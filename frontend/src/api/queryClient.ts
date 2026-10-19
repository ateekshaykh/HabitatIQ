import axios from 'axios';
import { QueryClient } from '@tanstack/react-query';

const FIVE_MINUTES = 5 * 60 * 1000;

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // City data only changes when the backend refreshes live metrics, so a short cache is safe
      // and spares users the slow list/detail requests when they move between pages.
      staleTime: FIVE_MINUTES,
      gcTime: 30 * 60 * 1000,
      refetchOnWindowFocus: false,
      // Retry once for network and server errors; client errors (401, 404, 429...) will not improve.
      retry: (failureCount, error) => {
        if (axios.isAxiosError(error) && error.response && error.response.status < 500) return false;
        return failureCount < 1;
      },
    },
  },
});
