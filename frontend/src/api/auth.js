import api from './axios';

export const register = (data) => api.post('/auth/register', data);
export const login = (data) => api.post('/auth/login', data, { _noToast: true });
export const verifyEmail = (token) => api.post(`/auth/verify-email/${token}`);
