import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://api.qloudx.com/dev';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' }
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export const auth = {
  login: async (username: string, password: string) => {
    const { data } = await apiClient.post('/auth/login', { username, password });
    localStorage.setItem('access_token', data.access_token);
    localStorage.setItem('refresh_token', data.refresh_token);
    return data;
  },
  logout: async () => {
    await apiClient.post('/auth/logout');
    localStorage.clear();
  }
};

export const query = {
  execute: async (query: string) => {
    const { data } = await apiClient.post('/query/execute', { 
      query, 
      auto_visualize: true, 
      show_sql: true 
    });
    return data;
  },
  suggestions: async () => {
    const { data } = await apiClient.get('/query/suggestions');
    return data.suggestions;
  },
  history: async () => {
    const { data } = await apiClient.get('/query/history');
    return data.history;
  }
};

export const database = {
  connect: async (config: any) => {
    const { data } = await apiClient.post('/database/connect', config);
    return data;
  },
  test: async (config: any) => {
    const { data } = await apiClient.post('/database/test', config);
    return data;
  },
  schema: async () => {
    const { data } = await apiClient.get('/database/schema');
    return data;
  }
};
