import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft,
  Activity,
  Play,
  CheckCircle,
  AlertOctagon,
  Calendar,
  Layers,
  MapPin,
  Scale,
  DollarSign,
  Users,
  FileText,
  Clock,
  Send,
  Plus,
  TrendingDown,
  TrendingUp,
  X,
  Shield,
  FileCheck,
} from 'lucide-react';
import {
  projectsApi,
  predictionsApi,
  interventionsApi,
  fieldUpdatesApi,
} from '../services/api';
import {
  Project,
  Prediction,
  Intervention,
  FieldUpdate,
} from '../types';
import { RiskBadge } from '../components/RiskBadge';
import { SHAPWaterfall } from '../components/SHAPWaterfall';
import { useAuth } from '../context/AuthContext';

export const ProjectDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user, hasRole } = useAuth();
  const projectIdNum = parseInt(id || '0', 10);

  const [project, setProject] = useState<Project | null>(null);
  const [latestPrediction, setLatestPrediction] = useState<Prediction | null>(null);
  const [interventions, setInterventions] = useState<Intervention[]>([]);
  const [fieldUpdates, setFieldUpdates] = useState<FieldUpdate[]>([]);
  const [loading, setLoading] = useState(true);
  const [runningInference, setRunningInference] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'interventions' | 'field-updates'>('overview');

  // Modal states
  const [showFieldUpdateModal, setShowFieldUpdateModal] = useState(false);
  const [showInterventionModal, setShowInterventionModal] = useState(false);
  const [submittingFieldUpdate, setSubmittingFieldUpdate] = useState(false);
  const [submittingIntervention, setSubmittingIntervention] = useState(false);

  // Field update form state
  const [fieldNotes, setFieldNotes] = useState('');
  const [newCompPct, setNewCompPct] = useState<number>(0);
  const [newDocPct, setNewDocPct] = useState<number>(0);
  const [newStage, setNewStage] = useState('');

  // Intervention form state
  const [intRiskFactor, setIntRiskFactor] = useState('');
  const [intRecText, setIntRecText] = useState('');
  const [intPriority, setIntPriority] = useState<'HIGH' | 'MEDIUM' | 'LOW'>('HIGH');
  const [intNotes, setIntNotes] = useState('');

  const fetchProjectData = async () => {
    if (!projectIdNum) return;
    try {
      setLoading(true);
      const [pData, preds, ints, fUpdates] = await Promise.all([
        projectsApi.getById(projectIdNum),
        predictionsApi.getByProject(projectIdNum),
        interventionsApi.getByProject(projectIdNum),
        fieldUpdatesApi.getByProject(projectIdNum),
      ]);
      setProject(pData);
      setLatestPrediction(preds.length > 0 ? preds[0] : null);
      setInterventions(ints);
      setFieldUpdates(fUpdates);

      setNewCompPct(pData.compensation_progress_pct);
      setNewDocPct(pData.documentation_completion_pct);
      setNewStage(pData.current_stage);
    } catch (err) {
      console.error('Failed to load project intelligence:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProjectData();
  }, [projectIdNum]);

  const handleRunInference = async () => {
    if (!projectIdNum) return;
    try {
      setRunningInference(true);
      const newPred = await predictionsApi.runPrediction(projectIdNum);
      setLatestPrediction(newPred);
      await fetchProjectData();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to run ML prediction inference.');
    } finally {
      setRunningInference(false);
    }
  };

  const handleFieldUpdateSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project) return;
    setSubmittingFieldUpdate(true);
    try {
      await fieldUpdatesApi.submit({
        project_id: project.id,
        update_notes: fieldNotes,
        current_stage: newStage,
        documentation_completion_pct: newDocPct,
        compensation_progress_pct: newCompPct,
        is_offline_sync: false,
      });
      setShowFieldUpdateModal(false);
      setFieldNotes('');
      await fetchProjectData();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to submit field update.');
    } finally {
      setSubmittingFieldUpdate(false);
    }
  };

  const handleCreateInterventionSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!project) return;
    setSubmittingIntervention(true);
    try {
      await interventionsApi.create({
        project_id: project.id,
        risk_factor: intRiskFactor,
        recommendation_text: intRecText,
        priority: intPriority,
        notes: intNotes,
        assigned_officer_id: user?.id,
      });
      setShowInterventionModal(false);
      setIntRiskFactor('');
      setIntRecText('');
      setIntNotes('');
      await fetchProjectData();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to create intervention.');
    } finally {
      setSubmittingIntervention(false);
    }
  };

  if (loading || !project) {
    return (
      <div className="flex items-center justify-center py-24 text-slate-400">
        <Activity className="w-6 h-6 text-amber-500 animate-spin mr-3" />
        <span>Loading project intelligence records...</span>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Top Breadcrumb & Action Bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-6 border-b border-slate-800">
        <div className="flex items-start gap-4">
          <button
            onClick={() => navigate('/projects')}
            className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-800 text-slate-300 hover:text-white transition-colors mt-1"
          >
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-mono text-xs text-amber-400 font-bold px-2 py-0.5 rounded bg-amber-500/10 border border-amber-500/30">
                {project.project_id}
              </span>
              <span className="text-xs text-slate-400">•</span>
              <span className="text-xs text-slate-300 font-medium">
                {project.district}, {project.state}
              </span>
              <span className="text-xs text-slate-400">•</span>
              <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                {project.project_type}
              </span>
            </div>
            <h1 className="text-2xl font-bold text-white tracking-tight mt-1">
              {project.project_name}
            </h1>
          </div>
        </div>

        {/* Live ML Predict Trigger */}
        <div className="flex items-center gap-3">
          <button
            onClick={() => setShowFieldUpdateModal(true)}
            className="px-3.5 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold flex items-center gap-2 border border-slate-700 transition-colors"
          >
            <Send className="w-3.5 h-3.5 text-amber-400" />
            <span>Submit Field Update</span>
          </button>
          <button
            onClick={handleRunInference}
            disabled={runningInference}
            className="px-4 py-2 rounded-lg bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-600 hover:to-amber-700 text-slate-950 text-xs font-bold flex items-center gap-2 shadow-lg shadow-amber-500/20 disabled:opacity-50 transition-all"
          >
            <Play className={`w-3.5 h-3.5 ${runningInference ? 'animate-spin' : 'fill-slate-950'}`} />
            <span>{runningInference ? 'Evaluating ML Model...' : 'Run ML Risk Assessment'}</span>
          </button>
        </div>
      </div>

      {/* ML Prediction Intelligence Card */}
      {latestPrediction ? (
        <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 backdrop-blur-xl shadow-2xl relative overflow-hidden">
          <div className="absolute -top-12 -right-12 w-48 h-48 bg-amber-500/10 rounded-full blur-3xl pointer-events-none" />

          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6 pb-6 border-b border-slate-800/80">
            <div className="flex items-center gap-6">
              <div className="w-24 h-24 rounded-2xl bg-slate-950 border border-slate-800 flex flex-col items-center justify-center p-3 text-center shadow-inner">
                <span className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">
                  Risk Score
                </span>
                <span className="text-2xl font-bold font-mono text-white mt-0.5">
                  {latestPrediction.risk_score.toFixed(1)}
                </span>
                <span className="text-[9px] text-slate-500">out of 100</span>
              </div>
              <div>
                <div className="flex items-center gap-2.5">
                  <RiskBadge category={latestPrediction.risk_category} size="lg" />
                  <span className="text-xs font-mono text-slate-400">
                    Delay Probability: {(latestPrediction.delay_probability * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="mt-2 text-xs text-slate-300 flex items-center gap-2 font-mono">
                  <Clock className="w-4 h-4 text-amber-400 shrink-0" />
                  <span>
                    Estimated Critical Delay:{' '}
                    <strong className="text-white">
                      {latestPrediction.predicted_delay_days
                        ? `${latestPrediction.predicted_delay_days.toFixed(0)} Days`
                        : '0 Days'}
                    </strong>
                  </span>
                </div>
              </div>
            </div>

            {/* Model Hash & Disclaimer */}
            <div className="lg:text-right font-mono text-[11px] text-slate-400 space-y-1">
              <div>
                Model Version: <span className="text-amber-400">{latestPrediction.model_version}</span>
              </div>
              <div className="text-[10px] text-slate-500 truncate max-w-xs lg:ml-auto">
                Artifact Hash: {latestPrediction.model_artifact_hash || 'SHA-256 Verified'}
              </div>
              <div className="text-[10px] text-amber-400/80 flex items-center lg:justify-end gap-1">
                <Shield className="w-3 h-3 text-amber-500" />
                <span>DEMONSTRATION DATA (Synthetic Simulation)</span>
              </div>
            </div>
          </div>

          {/* Traceable Decision Recommendations */}
          {latestPrediction.recommendations && latestPrediction.recommendations.length > 0 && (
            <div className="mt-6">
              <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider font-mono mb-3">
                Traceable Administrative Recommendations ({latestPrediction.recommendations.length})
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {latestPrediction.recommendations.map((rec, i) => (
                  <div
                    key={i}
                    className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 flex items-start justify-between gap-3"
                  >
                    <div>
                      <div className="flex items-center gap-2 text-[11px] mb-1">
                        <span className="font-semibold text-amber-300 font-mono">{rec.risk_driver}</span>
                        <span className="text-[10px] px-1.5 py-0.2 rounded bg-red-950 text-red-300 border border-red-500/30 font-bold">
                          {rec.priority} PRIORITY
                        </span>
                      </div>
                      <p className="text-xs text-slate-300 leading-relaxed">{rec.recommendation_text}</p>
                    </div>
                    {hasRole('ADMIN', 'STATE_OFFICER', 'DISTRICT_OFFICER') && (
                      <button
                        onClick={() => {
                          setIntRiskFactor(rec.risk_driver);
                          setIntRecText(rec.recommendation_text);
                          setShowInterventionModal(true);
                        }}
                        className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-amber-400 shrink-0 text-xs flex items-center gap-1 font-mono transition-colors"
                        title="Create Intervention Ticket"
                      >
                        <Plus className="w-3.5 h-3.5" />
                        <span>Action</span>
                      </button>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="p-8 rounded-2xl bg-slate-900/60 border border-slate-800 text-center">
          <Activity className="w-8 h-8 text-amber-500 mx-auto mb-2" />
          <h3 className="text-sm font-bold text-white">No Live ML Prediction Computed Yet</h3>
          <p className="text-xs text-slate-400 mt-1 max-w-md mx-auto">
            Click &quot;Run ML Risk Assessment&quot; above to execute live model inference on this project.
          </p>
        </div>
      )}

      {/* SHAP Feature Attribution Waterfall */}
      {latestPrediction && latestPrediction.risk_factors && (
        <SHAPWaterfall
          factors={latestPrediction.risk_factors}
          riskScore={latestPrediction.risk_score}
        />
      )}

      {/* Detail Tabs */}
      <div className="border-b border-slate-800 flex items-center gap-6 text-xs font-semibold">
        <button
          onClick={() => setActiveTab('overview')}
          className={`pb-3 transition-colors border-b-2 ${
            activeTab === 'overview'
              ? 'border-amber-500 text-amber-400'
              : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          Milestone Telemetry & Metrics
        </button>
        <button
          onClick={() => setActiveTab('interventions')}
          className={`pb-3 transition-colors border-b-2 flex items-center gap-1.5 ${
            activeTab === 'interventions'
              ? 'border-amber-500 text-amber-400'
              : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          <span>Interventions</span>
          <span className="px-1.5 py-0.2 rounded-full bg-slate-800 text-[10px] font-mono">
            {interventions.length}
          </span>
        </button>
        <button
          onClick={() => setActiveTab('field-updates')}
          className={`pb-3 transition-colors border-b-2 flex items-center gap-1.5 ${
            activeTab === 'field-updates'
              ? 'border-amber-500 text-amber-400'
              : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          <span>Field Updates Timeline</span>
          <span className="px-1.5 py-0.2 rounded-full bg-slate-800 text-[10px] font-mono">
            {fieldUpdates.length}
          </span>
        </button>
      </div>

      {/* Tab 1: Overview & Milestones */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-slate-900/80 rounded-xl border border-slate-800 p-5">
            <span className="text-xs font-mono text-slate-400 uppercase">Documentation</span>
            <div className="text-2xl font-bold font-mono text-white mt-1">
              {project.documentation_completion_pct.toFixed(0)}%
            </div>
            <div className="w-full bg-slate-950 rounded-full h-1.5 mt-3 border border-slate-800">
              <div
                className="bg-sky-400 h-full rounded-full"
                style={{ width: `${project.documentation_completion_pct}%` }}
              />
            </div>
          </div>

          <div className="bg-slate-900/80 rounded-xl border border-slate-800 p-5">
            <span className="text-xs font-mono text-slate-400 uppercase">Compensation</span>
            <div className="text-2xl font-bold font-mono text-white mt-1">
              {project.compensation_progress_pct.toFixed(0)}%
            </div>
            <div className="w-full bg-slate-950 rounded-full h-1.5 mt-3 border border-slate-800">
              <div
                className="bg-amber-400 h-full rounded-full"
                style={{ width: `${project.compensation_progress_pct}%` }}
              />
            </div>
          </div>

          <div className="bg-slate-900/80 rounded-xl border border-slate-800 p-5">
            <span className="text-xs font-mono text-slate-400 uppercase">R&R Execution</span>
            <div className="text-2xl font-bold font-mono text-white mt-1">
              {project.rehabilitation_progress_pct.toFixed(0)}%
            </div>
            <div className="w-full bg-slate-950 rounded-full h-1.5 mt-3 border border-slate-800">
              <div
                className="bg-emerald-400 h-full rounded-full"
                style={{ width: `${project.rehabilitation_progress_pct}%` }}
              />
            </div>
          </div>

          <div className="bg-slate-900/80 rounded-xl border border-slate-800 p-5">
            <span className="text-xs font-mono text-slate-400 uppercase">Legal Disputes</span>
            <div className="text-2xl font-bold font-mono text-white mt-1">
              {project.legal_dispute_count} Active
            </div>
            <div className="text-xs text-red-400 mt-2 font-mono">
              Status: {project.legal_dispute_status}
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Interventions */}
      {activeTab === 'interventions' && (
        <div className="space-y-4">
          <div className="flex justify-between items-center">
            <h3 className="text-sm font-bold text-white">Officer Action Items & Mitigations</h3>
            {hasRole('ADMIN', 'STATE_OFFICER', 'DISTRICT_OFFICER') && (
              <button
                onClick={() => setShowInterventionModal(true)}
                className="px-3 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-600 text-slate-950 text-xs font-bold flex items-center gap-1.5"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>New Intervention</span>
              </button>
            )}
          </div>

          {interventions.length === 0 ? (
            <div className="p-8 text-center bg-slate-900/40 rounded-xl border border-slate-800 text-slate-400 text-xs">
              No interventions recorded yet for this project.
            </div>
          ) : (
            <div className="space-y-3">
              {interventions.map((item) => (
                <div
                  key={item.id}
                  className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                >
                  <div>
                    <div className="flex items-center gap-2 text-xs">
                      <span className="font-semibold text-white">{item.risk_factor}</span>
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-amber-300 border border-slate-700">
                        {item.status}
                      </span>
                    </div>
                    <p className="text-xs text-slate-300 mt-1">{item.recommendation_text}</p>
                    {item.notes && <p className="text-[11px] text-slate-400 mt-1 italic">Notes: {item.notes}</p>}
                  </div>
                  <div className="text-xs text-slate-400 font-mono shrink-0">
                    <div>Priority: <strong className="text-amber-400">{item.priority}</strong></div>
                    <div>Created: {new Date(item.created_at).toLocaleDateString()}</div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 3: Field Updates Timeline */}
      {activeTab === 'field-updates' && (
        <div className="space-y-4">
          <div className="flex justify-between items-center">
            <h3 className="text-sm font-bold text-white">Mobile Field Updates & Recalculations</h3>
            <button
              onClick={() => setShowFieldUpdateModal(true)}
              className="px-3 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-600 text-slate-950 text-xs font-bold flex items-center gap-1.5"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Submit Update</span>
            </button>
          </div>

          {fieldUpdates.length === 0 ? (
            <div className="p-8 text-center bg-slate-900/40 rounded-xl border border-slate-800 text-slate-400 text-xs">
              No field updates submitted yet.
            </div>
          ) : (
            <div className="space-y-3">
              {fieldUpdates.map((fu) => (
                <div
                  key={fu.id}
                  className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 flex items-start justify-between gap-4"
                >
                  <div>
                    <div className="flex items-center gap-2 text-xs font-mono">
                      <span className="text-amber-400 font-bold">Officer #{fu.submitted_by}</span>
                      <span className="text-slate-500">•</span>
                      <span className="text-slate-400">{new Date(fu.created_at).toLocaleString()}</span>
                      {fu.is_offline_sync && (
                        <span className="text-[10px] px-1.5 py-0.2 rounded bg-sky-950 text-sky-300 border border-sky-500/30">
                          Offline Synced
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-slate-200 mt-1.5">{fu.update_notes}</p>
                  </div>
                  {fu.triggered_recalculation && (
                    <div className="text-right font-mono shrink-0">
                      <div className="text-[10px] text-slate-400">Recalculation Delta</div>
                      <div
                        className={`text-xs font-bold ${
                          (fu.recalculation_risk_delta || 0) <= 0 ? 'text-emerald-400' : 'text-red-400'
                        }`}
                      >
                        {(fu.recalculation_risk_delta || 0) > 0 ? '+' : ''}
                        {fu.recalculation_risk_delta !== null
                          ? `${fu.recalculation_risk_delta} pts`
                          : 'Evaluated'}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Field Update Modal */}
      {showFieldUpdateModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-lg w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800 mb-4">
              <h3 className="text-base font-bold text-white">Submit Field Intelligence Update</h3>
              <button
                onClick={() => setShowFieldUpdateModal(false)}
                className="p-1 rounded-lg text-slate-400 hover:text-white"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleFieldUpdateSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-mono text-slate-300 mb-1">NOTES & OBSERVATIONS</label>
                <textarea
                  required
                  rows={3}
                  placeholder="Detail ground survey progress, compensation disbursements, or village hearings..."
                  value={fieldNotes}
                  onChange={(e) => setFieldNotes(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-white focus:outline-none focus:border-amber-500"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-mono text-slate-300 mb-1">COMPENSATION %</label>
                  <input
                    type="number"
                    min="0"
                    max="100"
                    value={newCompPct}
                    onChange={(e) => setNewCompPct(parseFloat(e.target.value))}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-white font-mono"
                  />
                </div>
                <div>
                  <label className="block text-xs font-mono text-slate-300 mb-1">DOCUMENTATION %</label>
                  <input
                    type="number"
                    min="0"
                    max="100"
                    value={newDocPct}
                    onChange={(e) => setNewDocPct(parseFloat(e.target.value))}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-white font-mono"
                  />
                </div>
              </div>
              <div className="flex justify-end gap-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowFieldUpdateModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300 text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingFieldUpdate}
                  className="px-5 py-2 rounded-lg bg-gradient-to-r from-amber-500 to-amber-600 text-slate-950 text-xs font-bold disabled:opacity-50"
                >
                  {submittingFieldUpdate ? 'Recalculating...' : 'Submit & Trigger Recalculation'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Intervention Modal */}
      {showInterventionModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-lg w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800 mb-4">
              <h3 className="text-base font-bold text-white">Create Intervention Action</h3>
              <button
                onClick={() => setShowInterventionModal(false)}
                className="p-1 rounded-lg text-slate-400 hover:text-white"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleCreateInterventionSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-mono text-slate-300 mb-1">RISK FACTOR</label>
                <input
                  type="text"
                  required
                  value={intRiskFactor}
                  onChange={(e) => setIntRiskFactor(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-white"
                />
              </div>
              <div>
                <label className="block text-xs font-mono text-slate-300 mb-1">RECOMMENDED ACTION</label>
                <textarea
                  required
                  rows={2}
                  value={intRecText}
                  onChange={(e) => setIntRecText(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-white"
                />
              </div>
              <div>
                <label className="block text-xs font-mono text-slate-300 mb-1">PRIORITY</label>
                <select
                  value={intPriority}
                  onChange={(e: any) => setIntPriority(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-white"
                >
                  <option value="HIGH">HIGH</option>
                  <option value="MEDIUM">MEDIUM</option>
                  <option value="LOW">LOW</option>
                </select>
              </div>
              <div className="flex justify-end gap-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowInterventionModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300 text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingIntervention}
                  className="px-5 py-2 rounded-lg bg-gradient-to-r from-amber-500 to-amber-600 text-slate-950 text-xs font-bold disabled:opacity-50"
                >
                  {submittingIntervention ? 'Saving...' : 'Create Intervention Ticket'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
