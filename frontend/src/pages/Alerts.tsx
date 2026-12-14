import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AlertOctagon,
  Bell,
  CheckCircle2,
  ExternalLink,
  ShieldAlert,
  AlertTriangle,
  Info,
} from 'lucide-react';
import { alertsApi } from '../services/api';
import { Alert } from '../types';

export const Alerts: React.FC = () => {
  const navigate = useNavigate();
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [severityFilter, setSeverityFilter] = useState<string>('');
  const [showUnacknowledgedOnly, setShowUnacknowledgedOnly] = useState<boolean>(false);
  const [loading, setLoading] = useState(true);

  const fetchAlerts = async () => {
    try {
      setLoading(true);
      const data = await alertsApi.list({
        severity: severityFilter || undefined,
        acknowledged: showUnacknowledgedOnly ? false : undefined,
        limit: 100,
      });
      setAlerts(data);
    } catch (err) {
      console.error('Failed to fetch alerts:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, [severityFilter, showUnacknowledgedOnly]);

  const handleAcknowledge = async (id: number) => {
    try {
      await alertsApi.acknowledge(id);
      setAlerts((prev) =>
        prev.map((a) => (a.id === id ? { ...a, is_acknowledged: true, acknowledged_at: new Date().toISOString() } : a))
      );
    } catch (err) {
      console.error('Failed to acknowledge alert:', err);
    }
  };

  const getSeverityBadge = (sev: string) => {
    switch (sev) {
      case 'CRITICAL':
        return 'bg-red-950/80 border-red-500/50 text-red-300 font-bold';
      case 'HIGH':
        return 'bg-orange-950/80 border-orange-500/50 text-orange-300 font-bold';
      case 'MEDIUM':
        return 'bg-amber-950/80 border-amber-500/50 text-amber-300';
      default:
        return 'bg-sky-950/80 border-sky-500/50 text-sky-300';
    }
  };

  return (
    <div className="space-y-6">
      {/* Title */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-800">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
            <AlertOctagon className="w-6 h-6 text-red-500" />
            <span>Infrastructure Early-Warning Alerts</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Automated notifications triggered by risk threshold breaches and legal stay orders
          </p>
        </div>

        {/* Filters */}
        <div className="flex items-center gap-3">
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-amber-500"
          >
            <option value="">All Severities</option>
            <option value="CRITICAL">CRITICAL</option>
            <option value="HIGH">HIGH</option>
            <option value="MEDIUM">MEDIUM</option>
            <option value="INFO">INFO</option>
          </select>

          <button
            onClick={() => setShowUnacknowledgedOnly(!showUnacknowledgedOnly)}
            className={`px-3 py-2 rounded-lg text-xs font-semibold border transition-colors ${
              showUnacknowledgedOnly
                ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
                : 'bg-slate-900 text-slate-400 border-slate-700 hover:text-white'
            }`}
          >
            {showUnacknowledgedOnly ? 'Unacknowledged Only' : 'Show All'}
          </button>
        </div>
      </div>

      {/* Alerts Feed */}
      {loading ? (
        <div className="text-center py-16 text-slate-500 text-xs">Loading alerts feed...</div>
      ) : alerts.length === 0 ? (
        <div className="p-12 text-center bg-slate-900/40 rounded-2xl border border-slate-800 text-slate-400 text-xs">
          No matching early-warning alerts found.
        </div>
      ) : (
        <div className="space-y-3">
          {alerts.map((alert) => (
            <div
              key={alert.id}
              className={`p-5 rounded-xl border backdrop-blur-md transition-all flex flex-col md:flex-row md:items-center justify-between gap-4 ${
                alert.is_acknowledged
                  ? 'bg-slate-900/40 border-slate-800/60 opacity-70'
                  : 'bg-slate-900/90 border-slate-800 shadow-lg'
              }`}
            >
              <div className="space-y-1.5 flex-1">
                <div className="flex items-center gap-2 flex-wrap text-xs">
                  <span
                    className={`px-2 py-0.5 rounded font-mono text-[10px] border ${getSeverityBadge(
                      alert.severity
                    )}`}
                  >
                    {alert.severity}
                  </span>
                  <span className="font-mono text-slate-400 font-semibold">
                    {alert.alert_type.replace(/_/g, ' ')}
                  </span>
                  <span className="text-slate-500">•</span>
                  <span className="text-[11px] font-mono text-slate-500">
                    {new Date(alert.created_at).toLocaleString()}
                  </span>
                </div>
                <p className="text-xs text-slate-200 leading-relaxed font-medium">
                  {alert.message}
                </p>
              </div>

              <div className="flex items-center gap-3 shrink-0">
                <button
                  onClick={() => navigate(`/projects/${alert.project_id}`)}
                  className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white text-xs font-semibold flex items-center gap-1.5 border border-slate-700 transition-colors"
                >
                  <span>Project</span>
                  <ExternalLink className="w-3 h-3" />
                </button>

                {!alert.is_acknowledged ? (
                  <button
                    onClick={() => handleAcknowledge(alert.id)}
                    className="px-3 py-1.5 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 text-xs font-semibold border border-amber-500/40 transition-colors"
                  >
                    Acknowledge
                  </button>
                ) : (
                  <span className="text-xs text-emerald-400 font-mono flex items-center gap-1">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>Acknowledged</span>
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
