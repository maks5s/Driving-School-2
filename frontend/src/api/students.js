import api from './axios';

export const getStudents = (params) => api.get('/students/', { params });
export const getStudentDetails = (id) => api.get(`/students/${id}`);
export const updateStudyPlan = (planId, data) => api.patch(`/students/plans/${planId}`, data);
export const getInstructorsByQualification = (categoryId, transmissionId) =>
  api.get(`/instructors/by-qualification/categories/${categoryId}/transmissions/${transmissionId}`);
export const generatePracticeSchedule = (data) => api.post('/practice-schedules/generate', data);
export const confirmPracticeSchedule = (studyPlanId, slots) =>
  api.post(`/study-plans/${studyPlanId}/practice-schedule/confirm`, slots);
export const fetchGeneratedSlotParams = (studyPlanId, data) =>
  api.post(`/study-plans/${studyPlanId}/practice-schedule/parameters`, data);

export const getStudentRequests = (studentId) => api.get(`/students/${studentId}/requests`);
export const createStudentRequest = (data) => api.post('/students/requests', data);
export const getAllStudyRequests = (params) => api.get('/students/requests', { params });
export const processStudyRequest = (requestId, data) => api.patch(`/students/requests/${requestId}`, data);
