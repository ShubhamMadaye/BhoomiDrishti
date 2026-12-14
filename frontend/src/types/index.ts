export type UserRole = 'ADMIN' | 'STATE_OFFICER' | 'DISTRICT_OFFICER' | 'VIEWER';
export type RiskCategory = 'LOW' | 'MEDIUM' | 'HIGH' | 'UNASSESSED';
export type InterventionStatus = 'OPEN' | 'ASSIGNED' | 'IN_PROGRESS' | 'COMPLETED' | 'VERIFIED' | 'CLOSED';
export type AlertSeverity = 'INFO' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
export type ModelLifecycle = 'CANDIDATE' | 'VALIDATED' | 'APPROVED' | 'PRODUCTION' | 'RETIRED';

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  state_scope: string | null;
  district_scope: string | null;
  is_active: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user_id: number;
  role: UserRole;
  full_name: string;
}

export interface Project {
  id: number;
  project_id: string;
  project_name: string;
  project_type: string;
  state: string;
  district: string;
  land_area_ha: number;
  affected_families: number;
  latitude: number | null;
  longitude: number | null;
  current_stage: string;
  notification_status?: string;
  documentation_completion_pct: number;
  approval_status?: string;
  approval_delay_days: number;
  compensation_status?: string;
  compensation_progress_pct: number;
  legal_dispute_count: number;
  legal_dispute_status: string;
  possession_status?: string;
  rehabilitation_progress_pct: number;
  stakeholder_responsiveness_score: number;
  historical_authority_performance_score: number;
  project_start_date?: string;
  planned_completion_date?: string;
  is_synthetic: boolean;
  data_completeness_pct: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectListResponse {
  total: number;
  page: number;
  page_size: number;
  items: Project[];
}

export interface RiskFactor {
  feature: string;
  display_name: string;
  attribution_score: number;
  direction: 'INCREASING_RISK' | 'REDUCING_RISK';
  explanation: string;
  rank: number;
}

export interface Recommendation {
  risk_driver: string;
  recommendation_text: string;
  priority: 'HIGH' | 'MEDIUM' | 'LOW';
  responsible_role?: string;
}

export interface Prediction {
  id: number;
  project_id: number;
  delay_probability: number;
  risk_score: number;
  risk_category: RiskCategory;
  predicted_delay_days: number | null;
  model_version: string;
  model_artifact_hash: string | null;
  is_synthetic_evaluation: boolean;
  disclaimer: string;
  risk_factors: RiskFactor[];
  recommendations: Recommendation[];
  created_at: string;
}

export interface Intervention {
  id: number;
  project_id: number;
  risk_factor: string;
  recommendation_text: string;
  priority: 'HIGH' | 'MEDIUM' | 'LOW';
  status: InterventionStatus;
  assigned_officer_id: number | null;
  due_date: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface FieldUpdate {
  id: number;
  project_id: number;
  intervention_id: number | null;
  submitted_by: number;
  update_notes: string;
  triggered_recalculation: boolean;
  recalculation_risk_delta: number | null;
  is_offline_sync: boolean;
  created_at: string;
}

export interface Alert {
  id: number;
  project_id: number;
  alert_type: string;
  severity: AlertSeverity;
  message: string;
  is_acknowledged: boolean;
  acknowledged_at: string | null;
  created_at: string;
}

export interface KPISummary {
  total_projects: number;
  high_risk_count: number;
  medium_risk_count: number;
  low_risk_count: number;
  unassessed_count: number;
  avg_delay_probability: number;
  avg_risk_score: number;
  total_alerts: number;
  unacknowledged_alerts: number;
  disclaimer: string;
}

export interface RiskDistributionItem {
  risk_category: string;
  count: number;
  pct: number;
}

export interface TrendItem {
  month: string;
  avg_risk_score: number;
  prediction_count: number;
}

export interface ModelStatus {
  loaded: boolean;
  model_version: string;
  artifact_hash: string | null;
  features_count: number;
  is_synthetic_evaluation: boolean;
  disclaimer: string;
}

export interface GlobalDriver {
  feature: string;
  display_name: string;
  mean_abs_shap: number;
}
export interface ModelVersion {
  id: number;
  version: string;
  dataset_version: string;
  artifact_sha256: string | null;
  lifecycle_status: ModelLifecycle;
  primary_task: string | null;
  features_count: number | null;
  test_accuracy: number | null;
  test_roc_auc: number | null;
  test_f1: number | null;
  test_pr_auc: number | null;
  test_mae_days: number | null;
  test_rmse_days: number | null;
  test_r2: number | null;
  prediction_count: number | null;
  is_synthetic_evaluation: boolean;
  disclaimer: string | null;
}

export interface AuditLog {
  id: number;
  user_id: number | null;
  action: string;
  entity: string;
  entity_id: string | null;
  old_value: any;
  new_value: any;
  meta_data: any;
  ip_address: string | null;
  created_at: string;
}

export interface GISFeature {
  type: 'Feature';
  geometry: {
    type: 'Point';
    coordinates: [number, number]; // [lng, lat]
  };
  properties: {
    id: number;
    project_id: string;
    project_name: string;
    project_type: string;
    state: string;
    district: string;
    land_area_ha: number;
    affected_families: number;
    current_stage: string;
    risk_category: RiskCategory;
    risk_score: number | null;
    is_synthetic: boolean;
    coordinates_disclaimer: string;
    dataset_disclaimer: string;
  };
}

export interface GISCollection {
  type: 'FeatureCollection';
  features: GISFeature[];
  metadata: {
    total: number;
    coordinates_disclaimer: string;
    dataset_disclaimer: string;
  };
}
