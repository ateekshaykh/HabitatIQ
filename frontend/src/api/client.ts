import axios from 'axios';
import { City, CityDetail, ComparisonResult } from '../types';

// Use environment variable for production, fallback to relative path for dev
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const fetchCities = async (search?: string): Promise<City[]> => {
  const params = search ? { search } : {};
  const response = await apiClient.get<City[]>('/cities/', { params });
  return response.data;
};

export const fetchCityCount = async (): Promise<number> => {
  const response = await apiClient.get<{count: number}>('/cities/count/');
  return response.data.count;
};

export const fetchCityDetail = async (cityName: string): Promise<CityDetail> => {
  const response = await apiClient.get<CityDetail>(`/city/${cityName}/`);
  return response.data;
};

export const compareCities = async (cities: string[]): Promise<ComparisonResult> => {
  const response = await apiClient.post<ComparisonResult>('/compare/', { cities });
  return response.data;
};

export const sendChatMessage = async (message: string): Promise<any> => {
  const response = await apiClient.post('/ai/chat/', { message });
  return response.data;
};

export const verifyAccessCode = async (code: string): Promise<{valid: boolean; message: string}> => {
  const response = await apiClient.post('/auth/verify/', { code });
  return response.data;
};

export const checkAuthRequired = async (): Promise<{required: boolean}> => {
  const response = await apiClient.get('/auth/verify/');
  return response.data;
};

export const logout = (): void => {
  localStorage.removeItem('habitatiq_auth');
  window.location.reload();
};
