import axios from 'axios';
import { toast } from 'react-toastify';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status >= 400 && error.response.status < 500) {
      const detail = error.response.data?.detail;
      const message = typeof detail === 'string' ? detail : JSON.stringify(detail);
      if (!error.config?._noToast) {
        toast.error(message || 'Виникла помилка');
      }
    }
    return Promise.reject(error);
  }
);

export default api;
