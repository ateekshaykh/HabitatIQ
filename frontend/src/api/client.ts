import axios from 'axios';
import { ChatHistoryItem, ChatResponse, City, CityDetail, ComparisonResult } from '../types';

// Use environment variable for production, fallback to relative path for dev
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

const TOKEN_KEY = 'habitatiq_token';

export const getToken = (): string | null => localStorage.getItem(TOKEN_KEY);
export const setToken = (token: string): void => localStorage.setItem(TOKEN_KEY, token);
export const clearToken = (): void => localStorage.removeItem(TOKEN_KEY);

apiClient.interceptors.request.use((config) => {
  const token = getToken();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// An expired or invalid token sends the user back to the login page.
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const isVerifyCall = error.config?.url?.includes('/auth/verify');
    if (error.response?.status === 403 && !isVerifyCall && getToken()) {
      clearToken();
      window.location.reload();
    }
    return Promise.reject(error);
  }
);

export const fetchCities = async (search?: string, signal?: AbortSignal): Promise<City[]> => {
  const params = search ? { search } : {};
  const response = await apiClient.get<City[]>('/cities/', { params, signal });
  return response.data;
};

export const fetchCityCount = async (signal?: AbortSignal): Promise<number> => {
  const response = await apiClient.get<{count: number}>('/cities/count/', { signal });
  return response.data.count;
};

export const fetchCityDetail = async (cityName: string, signal?: AbortSignal): Promise<CityDetail> => {
  const response = await apiClient.get<CityDetail>(`/city/${encodeURIComponent(cityName)}/`, { signal });
  return response.data;
};

export const compareCities = async (cities: string[]): Promise<ComparisonResult> => {
  const response = await apiClient.post<ComparisonResult>('/compare/', { cities });
  return response.data;
};

export const sendChatMessage = async (message: string, history: ChatHistoryItem[] = []): Promise<ChatResponse> => {
  const response = await apiClient.post<ChatResponse>('/ai/chat/', { message, history });
  return response.data;
};

export const verifyAccessCode = async (code: string): Promise<{valid: boolean; token?: string; message: string}> => {
  const response = await apiClient.post('/auth/verify/', { code });
  return response.data;
};

export const checkAuthRequired = async (): Promise<{required: boolean; authenticated: boolean}> => {
  const response = await apiClient.get('/auth/verify/');
  return response.data;
};

export const logout = (): void => {
  clearToken();
  window.location.reload();
};
