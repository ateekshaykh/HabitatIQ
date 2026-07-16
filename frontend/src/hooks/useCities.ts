import { useState, useEffect, useCallback } from 'react';
import { fetchCities, fetchCityCount } from '../api/client';
import { City } from '../types';

export const useCities = (initialSearch: string = '') => {
  const [cities, setCities] = useState<City[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [cityCount, setCityCount] = useState<number>(0);

  // First load just gets the count (fast, no API calls)
  useEffect(() => {
    const getCount = async () => {
      try {
        const count = await fetchCityCount();
        setCityCount(count);
      } catch (err) {
        console.error('Failed to get city count:', err);
      }
    };
    getCount();
  }, []);

  const fetchCitiesData = useCallback(async (search: string = '') => {
    try {
      setLoading(true);
      setError(null);
      const data = await fetchCities(search);
      setCities(data);
    } catch (err: any) {
      setError(err.response?.data?.error || err.message || 'Failed to fetch cities');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCitiesData(initialSearch);
  }, [fetchCitiesData, initialSearch]);

  return { cities, loading, error, refetch: fetchCitiesData, cityCount };
};
