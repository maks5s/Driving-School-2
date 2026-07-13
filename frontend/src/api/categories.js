import api from './axios';

export const getCategories = (params) => api.get('/categories/', { params });
export const getAllCategories = () => api.get('/categories/all');
export const createCategory = (data) => api.post('/categories/', data);
export const updateCategory = (id, data) => api.put(`/categories/${id}`, data);

export const getTransmissions = (params) => api.get('/transmissions/', { params });
export const getAllTransmissions = () => api.get('/transmissions/all');
export const createTransmission = (data) => api.post('/transmissions/', data);
export const updateTransmission = (id, data) => api.put(`/transmissions/${id}`, data);

export const getCategoryTransmissions = (params) => api.get('/category-transmissions/', { params });
export const getCategoryTransmissionDetails = (catId, transId) =>
  api.get(`/category-transmissions/categories/${catId}/transmissions/${transId}`);
export const getAllCategoryTransmissions = () => api.get('/category-transmissions/all');
export const createCategoryTransmission = (data) => api.post('/category-transmissions/', data);
export const updateCategoryTransmission = (catId, transId, data) =>
  api.put(`/category-transmissions/categories/${catId}/transmissions/${transId}`, data);
