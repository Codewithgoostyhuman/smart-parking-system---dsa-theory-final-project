import axios from 'axios';

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // Clear token and redirect to login if 401
      // But only if we are not already on login page to avoid loops
      const token = localStorage.getItem('token');
      if (token) {
          localStorage.removeItem('token');
          localStorage.removeItem('user');
          window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default api;
