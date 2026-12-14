import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  CheckSquare,
  Filter,
  ExternalLink,
  Edit2,
  Clock,
  UserCheck,
  X,
} from 'lucide-react';
import { interventionsApi, projectsApi } from '../services/api';
import { Intervention, InterventionStatus, Project } from '../types';
import { useAuth } from '../context/AuthContext';

export const Interventions: React.FC = () => {
  const navigate = useNavigate();
  const { hasRole } = useAuth();
  const [interventions, setInterventions] = useState<Intervention[]>([]);
  const [projectsMap, setProjectsMap] = useState<Record<number, Project>>({});
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [priorityFilter, setPriorityFilter] = useState<string>('');
  const [loading, setLoading] = useState(true);

  // Edit modal
  const [editingIntervention, setEditingIntervention] = useState<Intervention | null>(null);
  const [newStatus, setNewStatus] = useState<InterventionStatus>('IN_PROGRESS');
  const [newNotes, setNewNotes] = useState('');
  const [updating, setUpdating] = useState(false);

  const fetchInterventions = async () => {
    try {
      setLoading(true);
      // Fetch projects first to get names
      const pRes = await projectsApi.list({ page: 1, page_size: 100 });
      const pMap: Record<number, Project> = {};
      pRes.items.forEach((p) => {
        pMap[p.id] = p;
      });
      setProjectsMap(pMap);

      // Collect interventions across projects
      const allInts: Intervention[] = [];
      for (const p of pRes.items) {
        const ints = await interventionsApi.getByProject(p.id);
        allInts.push(...ints);
      }
      setInterventions(allInts);
    } catch (err) {
      console.error('Failed to load interventions:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInterventions();
  }, []);

  const handleUpdateIntervention = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingIntervention) return;
    setUpdating(true);
    try {
      const updated = await interventionsApi.update(editingIntervention.id, {
        status: newStatus,
        notes: newNotes,
      });
      setInterventions((prev) =>
        prev.map((item) => (item.id === updated.id ? updated : item))
      );
      setEditingIntervention(null);
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to update intervention status.');
    } finally {
      setUpdating(false);
    }
  };

  const filtered = interventions.filter((item) => {
    if (statusFilter && item.status !== statusFilter) return false;
    if (priorityFilter && item.priority !== priorityFilter) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Title */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-800">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
            <CheckSquare className="w-6 h-6 text-amber-500" />
            <span>Officer Interventions Tracker</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Assigned mitigation actions derived from predictive bottleneck analysis
          </p>
        </div>

        {/* Filters */}
        <div className="flex items-center gap-3">
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-amber-500"
          >
            <option value="">All Statuses</option>
            <option value="OPEN">OPEN</option>
            <option value="IN_PROGRESS">IN_PROGRESS</option>
            <option value="COMPLETED">COMPLETED</option>
            <option value="CLOSED">CLOSED</option>
          </select>

          <select
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-amber-500"
          >
            <option value="">All Priorities</option>
            <option value="HIGH">HIGH Priority</option>
            <option value="MEDIUM">MEDIUM Priority</option>
            <option value="LOW">LOW Priority</option>
          </select>
        </div>
      </div>

      {/* Interventions Table */}
      <div className="bg-slate-900/80 rounded-xl border border-slate-800 backdrop-blur-md overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-mono text-[11px] uppercase">
                <th className="py-3 px-4 font-semibold">Project & Risk Driver</th>
                <th className="py-3 px-4 font-semibold">Recommended Mitigation</th>
                <th className="py-3 px-4 font-semibold">Priority</th>
                <th className="py-3 px-4 font-semibold">Status</th>
                <th className="py-3 px-4 font-semibold">Created Date</th>
                <th className="py-3 px-4 font-semibold text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {loading ? (
                <tr>
                  <td colSpan={6} className="text-center py-12 text-slate-500">
                    Loading intervention records...
                  </td>
                </tr>
              ) : filtered.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center py-12 text-slate-500">
                    No active intervention actions found.
                  </td>
                </tr>
              ) : (
                filtered.map((item) => {
                  const proj = projectsMap[item.project_id];

                  return (
                    <tr key={item.id} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-3.5 px-4 font-medium">
                        <div className="font-semibold text-white">
                          {proj ? proj.project_name : `Project #${item.project_id}`}
                        </div>
                        <div className="text-[11px] font-mono text-amber-400 mt-0.5">
                          {item.risk_factor}
                        </div>
                      </td>
                      <td className="py-3.5 px-4 text-slate-300 max-w-xs leading-relaxed">
                        {item.recommendation_text}
                        {item.notes && (
                          <div className="text-[10px] text-slate-500 italic mt-1">
                            Notes: {item.notes}
                          </div>
                        )}
                      </td>
                      <td className="py-3.5 px-4 font-mono">
                        <span
                          className={`px-2 py-0.5 rounded text-[10px] font-bold border ${
                            item.priority === 'HIGH'
                              ? 'bg-red-950/70 border-red-500/40 text-red-300'
                              : 'bg-amber-950/70 border-amber-500/40 text-amber-300'
                          }`}
                        >
                          {item.priority}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 font-mono">
                        <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700 text-[10px]">
                          {item.status}
                        </span>
                      </td>
                      <td className="py-3.5 px-4 text-slate-400 font-mono text-[11px]">
                        {new Date(item.created_at).toLocaleDateString()}
                      </td>
                      <td className="py-3.5 px-4 text-right space-x-2">
                        {hasRole('ADMIN', 'STATE_OFFICER', 'DISTRICT_OFFICER') && (
                          <button
                            onClick={() => {
                              setEditingIntervention(item);
                              setNewStatus(item.status);
                              setNewNotes(item.notes || '');
                            }}
                            className="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] border border-slate-700"
                          >
                            Update
                          </button>
                        )}
                        <button
                          onClick={() => navigate(`/projects/${item.project_id}`)}
                          className="px-2 py-1 rounded bg-amber-500/10 hover:bg-amber-500/20 text-amber-300 text-[11px] border border-amber-500/30"
                        >
                          Project
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Edit Intervention Modal */}
      {editingIntervention && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-md w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800 mb-4">
              <h3 className="text-base font-bold text-white">Update Intervention Status</h3>
              <button
                onClick={() => setEditingIntervention(null)}
                className="p-1 rounded-lg text-slate-400 hover:text-white"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleUpdateIntervention} className="space-y-4">
              <div>
                <label className="block text-xs font-mono text-slate-300 mb-1">INTERVENTION STATUS</label>
                <select
                  value={newStatus}
                  onChange={(e: any) => setNewStatus(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-white"
                >
                  <option value="OPEN">OPEN</option>
                  <option value="ASSIGNED">ASSIGNED</option>
                  <option value="IN_PROGRESS">IN_PROGRESS</option>
                  <option value="COMPLETED">COMPLETED</option>
                  <option value="VERIFIED">VERIFIED</option>
                  <option value="CLOSED">CLOSED</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-mono text-slate-300 mb-1">OFFICER NOTES</label>
                <textarea
                  rows={3}
                  value={newNotes}
                  onChange={(e) => setNewNotes(e.target.value)}
                  placeholder="Record progress remarks or meeting outcomes..."
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-xs text-white focus:outline-none focus:border-amber-500"
                />
              </div>
              <div className="flex justify-end gap-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setEditingIntervention(null)}
                  className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300 text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={updating}
                  className="px-5 py-2 rounded-lg bg-gradient-to-r from-amber-500 to-amber-600 text-slate-950 text-xs font-bold disabled:opacity-50"
                >
                  {updating ? 'Saving...' : 'Update Status'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
