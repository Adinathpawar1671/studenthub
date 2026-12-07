import axios from 'axios';
const api = axios.create({baseURL: '/api', withCredentials: true});
api.interceptors.request.use(config => {
  config.headers['X-StudentHub-Client'] = 'browser';
  const csrf = document.cookie.split('; ').find(c => c.startsWith('studenthub_csrf='));
  if (csrf) config.headers['X-CSRF-Token'] = csrf.split('=')[1];
  return config;
});
export default api;
