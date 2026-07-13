import api from './axios';

export const getUserByEmail = (email) => api.get(`/users/${encodeURIComponent(email)}`, { _noToast: true });
export const getAdminMe = () => api.get('/users/admins/me');
export const getStudentMe = () => api.get('/users/students/me');
export const getInstructorMe = () => api.get('/users/instructors/me');
export const updateMe = (data) => api.put('/users/me', data);
export const changePassword = (data) => api.put('/users/me/password', data, { _noToast: true });
