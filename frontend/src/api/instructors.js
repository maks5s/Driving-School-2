import api from './axios';

export const getInstructors = (params) => api.get('/instructors/', { params });
export const getInstructorDetails = (id) => api.get(`/instructors/${id}`);
export const registerInstructor = (data) => api.post('/auth/register/instructor', data);
export const addQualification = (instructorId, data) =>
  api.post(`/instructors/${instructorId}/qualifications`, data);
export const deleteQualification = (instructorId, categoryId, transmissionId) =>
  api.delete(`/instructors/${instructorId}/qualifications/${categoryId}/${transmissionId}`);
export const getCategoryTransmissions = (params) => api.get('/category-transmissions/', { params });
