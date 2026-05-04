import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export async function queryTools(requirements) {
  try {
    const response = await api.post('/api/query', requirements);
    return response.data;
  } catch (error) {
    console.error('Query error:', error);
    throw new Error(error.response?.data?.detail || 'Failed to query tools');
  }
}

export async function getHealth() {
  try {
    const response = await api.get('/api/health');
    return response.data;
  } catch (error) {
    console.error('Health check error:', error);
    return null;
  }
}

export async function getQueryStats() {
  try {
    const response = await api.get('/api/query/stats');
    return response.data;
  } catch (error) {
    console.error('Stats error:', error);
    return null;
  }
}

export async function triggerRefresh(toolNames = null, force = false) {
  try {
    const response = await api.post('/api/refresh', {
      tool_names: toolNames,
      force: force,
    });
    return response.data;
  } catch (error) {
    console.error('Refresh error:', error);
    throw new Error(error.response?.data?.detail || 'Failed to trigger refresh');
  }
}

export async function getRefreshStatus(taskId) {
  try {
    const response = await api.get(`/api/refresh/status/${taskId}`);
    return response.data;
  } catch (error) {
    console.error('Status error:', error);
    return null;
  }
}

export async function getKBStats() {
  try {
    const response = await api.get('/api/kb/stats');
    return response.data;
  } catch (error) {
    console.error('KB stats error:', error);
    return null;
  }
}

export default api;
