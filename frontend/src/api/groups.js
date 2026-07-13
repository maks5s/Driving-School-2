import api from './axios';

export const getGroups = (params) => api.get('/groups/', { params });
export const getGroupDetails = (groupId) => api.get(`/groups/${groupId}`);
export const createGroup = (data) => api.post('/groups/', data);
export const updateGroup = (groupId, data) => api.put(`/groups/${groupId}`, data);
export const generateGroupSchedule = (data) => api.post('/group-schedules/generate', data);
export const confirmGroupSchedule = (groupId, slots) =>
  api.post(`/groups/${groupId}/schedule/confirm`, slots);
export const fetchGroupSlotParams = (groupId, data) =>
  api.post(`/groups/${groupId}/schedule/parameters`, data);
export const getInstructorsByCategory = (categoryId) =>
  api.get(`/instructors/by-qualification/categories/${categoryId}`);
export const getCategoriesAll = () => api.get('/categories/all');
export const getCategoriesActive = () => api.get('/categories/active');
export const getTransmissionsActive = () => api.get('/transmissions/active');
export const getCategoryTransmissionsActive = () => api.get('/category-transmissions/active');
export const getGroupsCreatedByCategory = (categoryId, transmissionId) =>
  api.get(`/groups/created/categories/${categoryId}/transmissions/${transmissionId}`);
