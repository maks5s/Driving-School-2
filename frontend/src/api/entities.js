import api from './axios';

export const getAllStudents = () => api.get('/students/all');
export const getAllInstructors = () => api.get('/instructors/all');
export const getAllGroups = () => api.get('/groups/all');
export const getAllCabinets = () => api.get('/cabinets/all');
export const getAllVehicles = () => api.get('/vehicles/all');
