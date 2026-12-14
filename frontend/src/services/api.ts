import axios from 'axios';
import {
  AuthResponse,
  User,
  Project,
  ProjectListResponse,
  Prediction,
  Intervention,
  FieldUpdate,
  Alert,
  KPISummary,
  RiskDistributionItem,
  TrendItem,
  ModelStatus,
  GlobalDriver,
  ModelVersion,
  AuditLog,
  GISCollection,
} from '../types';

const API_BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || '/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

// Request interceptor to attach JWT token
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('bhoomi_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor for auth expiration handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      if (!window.location.pathname.includes('/login')) {
        localStorage.removeItem('bhoomi_token');
        localStorage.removeItem('bhoomi_user');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// -------------------------------------------------------------
// Auth API
// -------------------------------------------------------------
export const authApi = {
  login: async (email: string, password: string): Promise<AuthResponse> => {
    const res = await apiClient.post<AuthResponse>('/auth/login', { email, password });
    return res.data;
  },
  getCurrentUser: async (): Promise<User> => {
    const res = await apiClient.get<User>('/auth/me');
    return res.data;
  },
};

// -------------------------------------------------------------
// Users API
// -------------------------------------------------------------
export const usersApi = {
  list: async (): Promise<User[]> => {
    const res = await apiClient.get<User[]>('/users');
    return res.data;
  },
  create: async (userData: Partial<User> & { password: string }): Promise<User> => {
    const res = await apiClient.post<User>('/users', userData);
    return res.data;
  },
  deactivate: async (userId: number): Promise<User> => {
    const res = await apiClient.patch<User>(`/users/${userId}/deactivate`);
    return res.data;
  },
};

// -------------------------------------------------------------
// Projects API
// -------------------------------------------------------------
export const projectsApi = {
  list: async (params?: {
    page?: number;
    page_size?: number;
    state?: string;
    district?: string;
    current_stage?: string;
  }): Promise<ProjectListResponse> => {
    const res = await apiClient.get<ProjectListResponse>('/projects', { params });
    return res.data;
  },
  getById: async (id: number): Promise<Project> => {
    const res = await apiClient.get<Project>(`/projects/${id}`);
    return res.data;
  },
  create: async (projectData: Partial<Project>): Promise<Project> => {
    const res = await apiClient.post<Project>('/projects', projectData);
    return res.data;
  },
  update: async (id: number, projectData: Partial<Project>): Promise<Project> => {
    const res = await apiClient.patch<Project>(`/projects/${id}`, projectData);
    return res.data;
  },
  delete: async (id: number): Promise<void> => {
    await apiClient.delete(`/projects/${id}`);
  },
};

// -------------------------------------------------------------
// Predictions API
// -------------------------------------------------------------
export const predictionsApi = {
  runPrediction: async (projectId: number): Promise<Prediction> => {
    const res = await apiClient.post<Prediction>(`/predictions/run/${projectId}`);
    return res.data;
  },
  getByProject: async (projectId: number): Promise<Prediction[]> => {
    const res = await apiClient.get<Prediction[]>(`/predictions/project/${projectId}`);
    return res.data;
  },
  getById: async (predictionId: number): Promise<Prediction> => {
    const res = await apiClient.get<Prediction>(`/predictions/${predictionId}`);
    return res.data;
  },
};

// -------------------------------------------------------------
// Interventions API
// -------------------------------------------------------------
export const interventionsApi = {
  getByProject: async (projectId: number): Promise<Intervention[]> => {
    const res = await apiClient.get<Intervention[]>(`/interventions/project/${projectId}`);
    return res.data;
  },
  create: async (data: Partial<Intervention>): Promise<Intervention> => {
    const res = await apiClient.post<Intervention>('/interventions', data);
    return res.data;
  },
  update: async (id: number, data: Partial<Intervention>): Promise<Intervention> => {
    const res = await apiClient.patch<Intervention>(`/interventions/${id}`, data);
    return res.data;
  },
};

// -------------------------------------------------------------
// Field Updates API
// -------------------------------------------------------------
export const fieldUpdatesApi = {
  getByProject: async (projectId: number): Promise<FieldUpdate[]> => {
    const res = await apiClient.get<FieldUpdate[]>(`/field-updates/project/${projectId}`);
    return res.data;
  },
  submit: async (data: any): Promise<FieldUpdate> => {
    const res = await apiClient.post<FieldUpdate>('/field-updates', data);
    return res.data;
  },
};

// -------------------------------------------------------------
// Alerts API
// -------------------------------------------------------------
export const alertsApi = {
  list: async (params?: { severity?: string; acknowledged?: boolean; limit?: number }): Promise<Alert[]> => {
    const res = await apiClient.get<Alert[]>('/alerts', { params });
    return res.data;
  },
  getByProject: async (projectId: number): Promise<Alert[]> => {
    const res = await apiClient.get<Alert[]>(`/alerts/project/${projectId}`);
    return res.data;
  },
  acknowledge: async (alertId: number): Promise<Alert> => {
    const res = await apiClient.patch<Alert>(`/alerts/${alertId}/acknowledge`);
    return res.data;
  },
};

// -------------------------------------------------------------
// GIS API
// -------------------------------------------------------------
export const gisApi = {
  getProjectsGeoJSON: async (params?: { state?: string; risk_category?: string }): Promise<GISCollection> => {
    const res = await apiClient.get<GISCollection>('/gis/projects', { params });
    return res.data;
  },
};

// -------------------------------------------------------------
// Analytics API
// -------------------------------------------------------------
export const analyticsApi = {
  getKPI: async (params?: { state?: string; district?: string }): Promise<KPISummary> => {
    const res = await apiClient.get<KPISummary>('/analytics/kpi', { params });
    return res.data;
  },
  getRiskDistribution: async (): Promise<RiskDistributionItem[]> => {
    const res = await apiClient.get<RiskDistributionItem[]>('/analytics/risk-distribution');
    return res.data;
  },
  getTrends: async (months: number = 6): Promise<TrendItem[]> => {
    const res = await apiClient.get<TrendItem[]>('/analytics/trends', { params: { months } });
    return res.data;
  },
  getModelStatus: async (): Promise<ModelStatus> => {
    const res = await apiClient.get<ModelStatus>('/analytics/model-status');
    return res.data;
  },
  getGlobalDrivers: async (top_k: number = 8): Promise<{ drivers: GlobalDriver[]; disclaimer: string }> => {
    const res = await apiClient.get<{ drivers: GlobalDriver[]; disclaimer: string }>('/analytics/global-drivers', {
      params: { top_k },
    });
    return res.data;
  },
};

// -------------------------------------------------------------
// Model Monitoring API
// -------------------------------------------------------------
export const modelMonitoringApi = {
  listVersions: async (): Promise<ModelVersion[]> => {
    const res = await apiClient.get<ModelVersion[]>('/model-monitoring');
    return res.data;
  },
  getVersion: async (version: string): Promise<ModelVersion> => {
    const res = await apiClient.get<ModelVersion>(`/model-monitoring/${version}`);
    return res.data;
  },
  promote: async (version: string): Promise<ModelVersion> => {
    const res = await apiClient.patch<ModelVersion>(`/model-monitoring/${version}/promote`);
    return res.data;
  },
};

// -------------------------------------------------------------
// Audit API
// -------------------------------------------------------------
export const auditApi = {
  list: async (params?: { entity?: string; action?: string; limit?: number }): Promise<AuditLog[]> => {
    const res = await apiClient.get<AuditLog[]>('/audit', { params });
    return res.data;
  },
};
