import api from './axios';

export const getCabinets = (params) => api.get('/cabinets/', { params });
export const createCabinet = (data) => api.post('/cabinets/', data);
export const updateCabinet = (id, data) => api.put(`/cabinets/${id}`, data);
