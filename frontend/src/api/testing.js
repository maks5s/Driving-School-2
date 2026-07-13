import api from './axios';

export const getStats = () => api.get('/testing/stats');
export const startTesting = () => api.get('/testing/start');
export const getThemeQuestions = (themeId) => api.get(`/testing/theme/${themeId}`);
export const getThemeUnanswered = (themeId) => api.get(`/testing/theme/${themeId}/unanswered`);
export const getThemeIncorrect = (themeId) => api.get(`/testing/theme/${themeId}/incorrect`);
export const submitAnswer = (testId, correct) =>
  api.post('/testing/answer', { test_id: testId, correct });

export const uploadTests = (file) => {
  const formData = new FormData();
  formData.append('file', file);
  return api.post('/testing/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    _noToast: true,
  });
};
