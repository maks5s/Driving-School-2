import api from './axios';

export const getVehicles = (params) => api.get('/vehicles/', { params });
export const createVehicle = (data) => api.post('/vehicles/', data);
export const updateVehicle = (id, data) => api.put(`/vehicles/${id}`, data);
export const getAllCategories = () => api.get('/categories/all');
export const getAllTransmissions = () => api.get('/transmissions/all');
export const getAllCategoryTransmissions = () => api.get('/category-transmissions/all');
