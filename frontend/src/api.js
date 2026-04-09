import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
});

export const generateSQL = async (question) => {
  const response = await api.post('/generate-sql', { question });
  return response.data;
};

export const runQuery = async (sql) => {
  const response = await api.post('/run-query', { sql });
  return response.data;
};

export const explainSQL = async (sql) => {
  const response = await api.post('/explain-sql', { sql });
  return response.data;
};

export default api;
