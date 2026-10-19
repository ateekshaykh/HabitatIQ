import { useState, useEffect, useCallback } from 'react';
import { fetchCities } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { City } from '../types';

export const useCities = (initialSearch: string = '') => {
  const [cities, setCities] = useState<City[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchCitiesData = useCallback(async (search: string = '') => {
    try {
      setLoading(true);
      setError(null);
      const data = await fetchCities(search);
      setCities(data);
    } catch (err: unknown) {
      setError(getErrorMessage(err, 'Failed to fetch cities'));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCitiesData(initialSearch);
  }, [fetchCitiesData, initialSearch]);

  return { cities, loading, error, refetch: fetchCitiesData };
};
