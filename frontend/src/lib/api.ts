import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:4000';

export const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: { 'Content-Type': 'application/json' },
});

// Attach JWT token from localStorage
api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('token');
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Redirect to /auth/login on 401
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && typeof window !== 'undefined') {
      localStorage.removeItem('token');
      window.location.href = '/auth/login';
    }
    return Promise.reject(err);
  }
);

// --- Auth ---
export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/token', { email, password }).then((r) => r.data),
};

// --- Jobs ---
export const jobsApi = {
  list: (params?: { status?: string; page?: number; size?: number }) =>
    api.get('/jobs/', { params }).then((r) => r.data),
  get: (id: string) => api.get(`/jobs/${id}`).then((r) => r.data),
  create: (data: object) => api.post('/jobs/', data).then((r) => r.data),
  update: (id: string, data: object) => api.patch(`/jobs/${id}`, data).then((r) => r.data),
};

// --- Resumes ---
export const resumesApi = {
  list: (params?: { skill?: string; page?: number }) =>
    api.get('/resumes/', { params }).then((r) => r.data),
  get: (id: string) => api.get(`/resumes/${id}`).then((r) => r.data),
  upload: (file: File, candidateName: string) => {
    const form = new FormData();
    form.append('file', file);
    form.append('candidateName', candidateName);
    return api.post('/resumes/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }).then((r) => r.data);
  },
};

// --- Matching ---
export const matchingApi = {
  run: (jobId: string, data: { model?: string; top_k?: number; resume_ids?: string[] }) =>
    api.post(`/matching/${jobId}`, data).then((r) => r.data),
  results: (jobId: string, params?: { top_k?: number; min_score?: number }) =>
    api.get(`/matching/${jobId}/results`, { params }).then((r) => r.data),
};

// --- Reviews ---
export const reviewsApi = {
  list: (params?: { job_id?: string; decision?: string }) =>
    api.get('/reviews/', { params }).then((r) => r.data),
  create: (data: { match_id: string; decision: string; notes?: string }) =>
    api.post('/reviews/', data).then((r) => r.data),
  addFeedback: (reviewId: string, data: { label: string; reason?: string }) =>
    api.post(`/reviews/${reviewId}/feedback`, data).then((r) => r.data),
};

// --- Models ---
export const modelsApi = {
  list: () => api.get('/models/').then((r) => r.data),
  production: () => api.get('/models/production').then((r) => r.data),
  promote: (id: string) => api.patch(`/models/${id}/promote`).then((r) => r.data),
};
