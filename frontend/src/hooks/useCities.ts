import { useQuery } from '@tanstack/react-query';
import { fetchCities, fetchCityCount, fetchCityDetail } from '../api/client';
import { getErrorMessage } from '../api/errors';

// Shared query keys so every page reads from, and warms, the same cache entries.
export const citiesQuery = (search = '') => ({
  queryKey: ['cities', search] as const,
  queryFn: ({ signal }: { signal: AbortSignal }) => fetchCities(search, signal),
});

export const cityCountQuery = () => ({
  queryKey: ['city-count'] as const,
  queryFn: ({ signal }: { signal: AbortSignal }) => fetchCityCount(signal),
});

export const cityDetailQuery = (name: string) => ({
  queryKey: ['city', name.toLowerCase()] as const,
  queryFn: ({ signal }: { signal: AbortSignal }) => fetchCityDetail(name, signal),
});

export const useCities = (search = '') => {
  const query = useQuery(citiesQuery(search));
  return {
    cities: query.data ?? [],
    loading: query.isPending,
    error: query.isError ? getErrorMessage(query.error, 'Failed to fetch cities') : null,
    refetch: query.refetch,
  };
};

export const useCityCount = () => useQuery(cityCountQuery());

export const useCityDetail = (name: string | undefined) =>
  useQuery({ ...cityDetailQuery(name ?? ''), enabled: !!name });
