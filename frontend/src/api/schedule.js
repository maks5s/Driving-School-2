import api from './axios';

export const fetchSchedule = (data) => api.post('/schedule/', data);

export const exportSchedule = (data) =>
  api.post('/schedule/export', data, { responseType: 'blob', _noToast: true });

export const fetchGroupScheduleParams = (scheduleId, data) =>
  api.post(`/group-schedules/${scheduleId}/parameters`, data);

export const updateGroupScheduleAdmin = (scheduleId, data) =>
  api.put(`/group-schedules/${scheduleId}/admin`, data);

export const updateGroupScheduleInstructor = (scheduleId, data) =>
  api.put(`/group-schedules/${scheduleId}/instructor`, data);

export const fetchPracticeScheduleParams = (scheduleId, data) =>
  api.post(`/practice-schedules/${scheduleId}/parameters`, data);

export const updatePracticeScheduleAdmin = (scheduleId, data) =>
  api.put(`/practice-schedules/${scheduleId}/admin`, data);

export const updatePracticeScheduleInstructor = (scheduleId, data) =>
  api.put(`/practice-schedules/${scheduleId}/instructor`, data);
