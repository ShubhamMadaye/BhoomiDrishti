import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Layers,
  AlertTriangle,
  TrendingUp,
  Bell,
  ArrowRight,
  RefreshCw,
  Activity,
  MapPin,
  ExternalLink,
  CheckCircle2,
  Sliders,
  ShieldAlert,
  Compass,
  Building2,
  Users,
} from 'lucide-react';
import { analyticsApi, projectsApi, alertsApi, predictionsApi } from '../services/api';
import { KPISummary, RiskDistributionItem, Project, Alert, GlobalDriver } from '../types';
import { RiskBadge } from '../components/RiskBadge';

export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const [kpi, setKpi] = useState<KPISummary | null>(null);
  const [distribution, setDistribution] = useState<RiskDistributionItem[]>([]);
  const [recentProjects, setRecentProjects] = useState<Project[]>([]);
  const [recentAlerts, setRecentAlerts] = useState<Alert[]>([]);
  const [globalDrivers, setGlobalDrivers] = useState<GlobalDriver[]>([]);
  const [loading, setLoading] = useState(true);
  const [predictingId, setPredictingId] = useState<number | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [kpiData, distData, projData, alertData, driversData] = await Promise.all([
        analyticsApi.getKPI(),
        analyticsApi.getRiskDistribution(),
        projectsApi.list({ page: 1, page_size: 6 }),
        alertsApi.list({ limit: 5 }),
        analyticsApi.getGlobalDrivers(5),
      ]);
      setKpi(kpiData);
      setDistribution(distData);
      setRecentProjects(projData.items);
      setRecentAlerts(alertData);
      setGlobalDrivers(driversData.drivers);
    } catch (err) {
      console.error('Error fetching dashboard telemetry:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleQuickPredict = async (projectId: number, e: React.MouseEvent) => {
    e.stopPropagation();
    try {
      setPredictingId(projectId);
      await predictionsApi.runPrediction(projectId);
      await fetchData();
    } catch (err) {
      console.error('Quick prediction failed:', err);
    } finally {
      setPredictingId(null);
    }
  };

  const handleAcknowledgeAlert = async (alertId: number) => {
    try {
      await alertsApi.acknowledge(alertId);
      setRecentAlerts((prev) =>
        prev.map((a) => (a.id === alertId ? { ...a, is_acknowledged: true } : a))
      );
    } catch (err) {
      console.error('Failed to acknowledge alert:', err);
    }
  };

  const highRiskPct = kpi?.total_projects && kpi.total_projects > 0
    ? Math.round((kpi.high_risk_count / kpi.total_projects) * 100)
    : 0;

  return (
    <div className="space-y-8 font-sans">
      {/* Top Banner / Executive Title */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-6 border-b border-slate-800/80">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-2xl font-bold font-heading text-white tracking-tight">
              Executive Command Center
            </h1>
            <span className="text-[10px] bg-emerald-500/10 text-emerald-400 font-mono font-semibold px-2 py-0.5 rounded border border-emerald-500/30 flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              LIVE TELEMETRY
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1 font-sans">
            AI-based predictive land acquisition risk oversight, dispute telemetry, and early warning analytics
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/gis')}
            className="px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-200 text-xs font-semibold flex items-center gap-2 border border-slate-800 hover:border-slate-700 transition-colors shadow-sm"
          >
            <MapPin className="w-3.5 h-3.5 text-amber-400" />
            <span>GIS Command Map</span>
          </button>
          <button
            onClick={() => navigate('/projects')}
            className="px-4 py-2 rounded-xl bg-amber-500 hover:bg-amber-400 text-slate-950 text-xs font-bold flex items-center gap-2 shadow-lg shadow-amber-500/20 transition-all"
          >
            <span>View All Projects</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* ASYMMETRICAL BENTO GRID TIER (Non-uniform, organic hierarchy) */}
      <div className="grid grid-cols-12 gap-5 items-stretch">
        {/* Bento Lead Card: Total Land Assets & Acquisition Scope (Col-span 12 on mobile, 5 on desktop) */}
        <div className="col-span-12 lg:col-span-5 rounded-2xl bg-gradient-to-br from-slate-900/90 via-slate-900/80 to-slate-950/90 border border-slate-800/90 p-6 flex flex-col justify-between shadow-xl relative overflow-hidden group hover:border-slate-700 transition-all">
          <div className="absolute top-0 right-0 w-48 h-48 bg-amber-500/5 rounded-full blur-3xl pointer-events-none" />
          <div>
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-mono uppercase tracking-wider font-semibold text-slate-400">
                Monitored Infrastructure Corridors
              </span>
              <div className="p-2 rounded-xl bg-slate-800/80 border border-slate-700/60 text-amber-400">
                <Layers className="w-4 h-4" />
              </div>
            </div>

            <div className="mt-4 flex items-baseline gap-3">
              {loading ? (
                <div className="h-10 w-24 bg-slate-800 animate-pulse rounded-lg" />
              ) : (
                <span className="text-4xl font-extrabold font-heading text-white tracking-tight tabular-nums">
                  {kpi?.total_projects ?? 0}
                </span>
              )}
              <span className="text-xs font-medium text-slate-400">Active Acquisition Projects</span>
            </div>

            <p className="mt-2 text-xs text-slate-400 leading-relaxed">
              Multi-district infrastructure tracks spanning highway expansion, industrial corridors, and public utility rights-of-way.
            </p>
          </div>

          <div className="mt-6 pt-4 border-t border-slate-800/80 flex items-center justify-between text-xs text-slate-400 font-mono">
            <div className="flex items-center gap-1.5">
              <Building2 className="w-3.5 h-3.5 text-slate-500" />
              <span>National Portfolio Registry</span>
            </div>
            <button
              onClick={() => navigate('/projects')}
              className="text-amber-400 hover:text-amber-300 flex items-center gap-1 transition-colors text-[11px]"
            >
              <span>Explore</span>
              <ArrowRight className="w-3 h-3" />
            </button>
          </div>
        </div>

        {/* Bento High-Risk Sentinel Card: Asymmetrical Alert Focus (Col-span 12 on mobile, 4 on desktop) */}
        <div className="col-span-12 sm:col-span-6 lg:col-span-4 rounded-2xl bg-gradient-to-br from-red-950/30 via-slate-900/90 to-slate-950/90 border border-red-500/30 p-6 flex flex-col justify-between shadow-xl hover:border-red-500/50 transition-all">
          <div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-red-400 animate-pulse" />
                <span className="text-[11px] font-mono uppercase tracking-wider font-semibold text-red-300">
                  Critical Delay Risk
                </span>
              </div>
              <div className="p-2 rounded-xl bg-red-950/60 border border-red-500/40 text-red-400">
                <AlertTriangle className="w-4 h-4" />
              </div>
            </div>

            <div className="mt-4 flex items-baseline gap-2">
              {loading ? (
                <div className="h-10 w-20 bg-slate-800 animate-pulse rounded-lg" />
              ) : (
                <span className="text-4xl font-extrabold font-heading text-red-100 tracking-tight tabular-nums">
                  {kpi?.high_risk_count ?? 0}
                </span>
              )}
              <span className="text-xs font-mono text-red-300/80">
                ({highRiskPct}% of portfolio)
              </span>
            </div>

            <div className="mt-3 inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-red-950/60 border border-red-500/30 text-[11px] font-mono text-red-200">
              <ShieldAlert className="w-3 h-3 text-red-400" />
              <span>Model Risk Score ≥ 70 / 100</span>
            </div>
          </div>

          <div className="mt-6 pt-4 border-t border-slate-800/80 flex items-center justify-between text-xs">
            <span className="text-slate-400 text-[11px]">Immediate intervention advised</span>
            <button
              onClick={() => navigate('/projects?risk=HIGH')}
              className="text-red-400 hover:text-red-300 text-[11px] font-mono font-semibold underline underline-offset-4"
            >
              Filter High Risk
            </button>
          </div>
        </div>

        {/* Bento Stacked Twin Tiles: Mean Index + Sentinel Alerts (Col-span 12 on mobile, 3 on desktop) */}
        <div className="col-span-12 sm:col-span-6 lg:col-span-3 flex flex-col gap-4">
          {/* Tile A: Average Risk Index */}
          <div className="flex-1 rounded-2xl bg-slate-900/80 border border-slate-800/90 p-4 flex flex-col justify-between hover:border-slate-700 transition-all shadow-md">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
                Mean Risk Index
              </span>
              <TrendingUp className="w-3.5 h-3.5 text-amber-400" />
            </div>
            <div className="my-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold font-mono text-white tabular-nums">
                {kpi?.avg_risk_score ? kpi.avg_risk_score.toFixed(1) : '0.0'}
              </span>
              <span className="text-slate-500 text-xs">/ 100</span>
            </div>
            <div className="text-[10px] font-mono text-slate-400 flex items-center justify-between">
              <span>Mean Delay Prob:</span>
              <span className="text-amber-400 font-semibold">
                {(kpi?.avg_delay_probability ? (kpi.avg_delay_probability * 100).toFixed(1) : '0')}%
              </span>
            </div>
          </div>

          {/* Tile B: Live Alerts Telemetry */}
          <div className="flex-1 rounded-2xl bg-slate-900/80 border border-slate-800/90 p-4 flex flex-col justify-between hover:border-slate-700 transition-all shadow-md">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-mono uppercase tracking-wider text-slate-400">
                Active Risk Alerts
              </span>
              <div className="relative">
                <Bell className="w-3.5 h-3.5 text-slate-400" />
                {(kpi?.unacknowledged_alerts ?? 0) > 0 && (
                  <span className="absolute -top-1 -right-1 w-2 h-2 rounded-full bg-red-500 animate-pulse" />
                )}
              </div>
            </div>
            <div className="my-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold font-mono text-white tabular-nums">
                {kpi?.unacknowledged_alerts ?? 0}
              </span>
              <span className="text-slate-500 text-xs font-mono">Unread</span>
            </div>
            <div className="text-[10px] font-mono text-slate-400 flex items-center justify-between">
              <span>Lifetime: {kpi?.total_alerts ?? 0}</span>
              <button
                onClick={() => navigate('/alerts')}
                className="text-amber-400 hover:text-amber-300 font-semibold"
              >
                View Feed →
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* ORGANIC RISK DISTRIBUTION BANNER */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-5 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-3 text-xs">
          <div className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-400" />
            <span className="font-semibold text-slate-200 uppercase tracking-wider font-mono text-[11px]">
              National Land Acquisition Risk Distribution
            </span>
          </div>
          <span className="text-slate-400 font-mono text-[11px]">
            {kpi?.total_projects ?? 0} Total Evaluated Projects
          </span>
        </div>

        {/* Asymmetrical Weighted Progress Bar */}
        <div className="h-3 w-full rounded-full bg-slate-950 flex overflow-hidden p-0.5 border border-slate-800">
          {distribution.map((item) => {
            if (item.count === 0) return null;
            let bg = 'bg-slate-700';
            if (item.risk_category === 'HIGH') bg = 'bg-red-500';
            if (item.risk_category === 'MEDIUM') bg = 'bg-amber-500';
            if (item.risk_category === 'LOW') bg = 'bg-emerald-500';

            return (
              <div
                key={item.risk_category}
                style={{ width: `${item.pct}%` }}
                className={`${bg} h-full transition-all duration-500 rounded-sm mx-0.5 first:ml-0 last:mr-0`}
                title={`${item.risk_category}: ${item.count} projects (${item.pct}%)`}
              />
            );
          })}
        </div>

        {/* Staggered Legend Chips */}
        <div className="flex flex-wrap items-center gap-5 mt-3 text-xs font-mono">
          {distribution.map((item) => (
            <div key={item.risk_category} className="flex items-center gap-2">
              <span
                className={`w-2 h-2 rounded-full ${item.risk_category === 'HIGH'
                  ? 'bg-red-500'
                  : item.risk_category === 'MEDIUM'
                    ? 'bg-amber-500'
                    : item.risk_category === 'LOW'
                      ? 'bg-emerald-500'
                      : 'bg-slate-600'
                  }`}
              />
              <span className="text-slate-300 font-semibold">{item.risk_category}:</span>
              <span className="text-slate-400 tabular-nums">{item.count} ({item.pct}%)</span>
            </div>
          ))}
        </div>
      </div>

      {/* ASYMMETRICAL 12-COLUMN MAIN STAGE */}
      <div className="grid grid-cols-12 gap-6 items-start">
        {/* Left Column: Priority Infrastructure Projects Table (Col-span 12 on mobile, 8 on desktop) */}
        <div className="col-span-12 lg:col-span-8 rounded-2xl bg-slate-900/60 border border-slate-800/80 p-6 flex flex-col shadow-sm">
          <div className="flex items-center justify-between pb-4 border-b border-slate-800/80 mb-4">
            <div>
              <h2 className="text-base font-bold font-heading text-white flex items-center gap-2">
                <span>Priority Infrastructure Projects</span>
                <span className="text-[10px] bg-slate-800 text-slate-300 px-2 py-0.5 rounded font-mono border border-slate-700">
                  Live ML Assessable
                </span>
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                Real-time delay probability assessment and milestone completion tracking
              </p>
            </div>
            <button
              onClick={() => navigate('/projects')}
              className="text-xs font-semibold text-amber-400 hover:text-amber-300 flex items-center gap-1 transition-colors"
            >
              <span>Full Registry</span>
              <ExternalLink className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="flex-1 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800/80 text-slate-400 font-mono text-[11px] uppercase">
                  <th className="pb-3 font-semibold">Project & Location</th>
                  <th className="pb-3 font-semibold">Stage</th>
                  <th className="pb-3 font-semibold">Scale</th>
                  <th className="pb-3 font-semibold">Compensation</th>
                  <th className="pb-3 font-semibold text-right">ML Assessment</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/50">
                {recentProjects.map((p) => (
                  <tr
                    key={p.id}
                    onClick={() => navigate(`/projects/${p.id}`)}
                    className="hover:bg-slate-800/30 cursor-pointer transition-colors group"
                  >
                    <td className="py-3.5 pr-3">
                      <div className="font-semibold text-slate-100 group-hover:text-amber-400 transition-colors">
                        {p.project_name}
                      </div>
                      <div className="text-[11px] text-slate-400 flex items-center gap-1.5 mt-0.5">
                        <span className="font-mono text-slate-500">{p.project_id}</span>
                        <span>•</span>
                        <span>{p.district}, {p.state}</span>
                      </div>
                    </td>
                    <td className="py-3.5 pr-3">
                      <span className="px-2 py-0.5 rounded-md bg-slate-800/90 text-slate-300 border border-slate-700/80 text-[11px] font-medium">
                        {p.current_stage}
                      </span>
                    </td>
                    <td className="py-3.5 pr-3 font-mono text-slate-300 text-[11px] tabular-nums">
                      <div>{p.land_area_ha.toFixed(1)} ha</div>
                      <div className="text-slate-500 text-[10px]">{p.affected_families} families</div>
                    </td>
                    <td className="py-3.5 pr-3">
                      <div className="w-24">
                        <div className="flex justify-between text-[10px] font-mono text-slate-400 mb-1 tabular-nums">
                          <span>{p.compensation_progress_pct.toFixed(0)}%</span>
                        </div>
                        <div className="w-full bg-slate-950 rounded-full h-1.5 border border-slate-800 overflow-hidden">
                          <div
                            className={`h-full rounded-full ${p.compensation_progress_pct >= 70
                              ? 'bg-emerald-400'
                              : p.compensation_progress_pct >= 40
                                ? 'bg-amber-400'
                                : 'bg-red-400'
                              }`}
                            style={{ width: `${Math.min(100, p.compensation_progress_pct)}%` }}
                          />
                        </div>
                      </div>
                    </td>
                    <td className="py-3.5 text-right">
                      <button
                        onClick={(e) => handleQuickPredict(p.id, e)}
                        disabled={predictingId === p.id}
                        className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-amber-500/20 text-slate-300 hover:text-amber-300 border border-slate-700 hover:border-amber-500/40 text-[11px] font-mono font-medium transition-all"
                      >
                        {predictingId === p.id ? 'Analyzing...' : 'Run ML'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Right Column: Staggered Intelligence Rail (Col-span 12 on mobile, 4 on desktop) */}
        <div className="col-span-12 lg:col-span-4 space-y-5">
          {/* Recent Alerts Feed */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-5 shadow-sm">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800/80 mb-3">
              <h3 className="text-sm font-bold font-heading text-white flex items-center gap-2">
                <Bell className="w-4 h-4 text-amber-400" />
                <span>Early-Warning Alerts</span>
              </h3>
              <button
                onClick={() => navigate('/alerts')}
                className="text-[11px] font-mono text-slate-400 hover:text-amber-400 transition-colors"
              >
                View All →
              </button>
            </div>

            <div className="space-y-3">
              {recentAlerts.length === 0 ? (
                <div className="text-xs text-slate-500 py-4 text-center">No active critical alerts</div>
              ) : (
                recentAlerts.map((alert) => (
                  <div
                    key={alert.id}
                    className={`p-3 rounded-xl border text-xs transition-all ${alert.is_acknowledged
                      ? 'bg-slate-950/40 border-slate-800/60 opacity-60'
                      : alert.severity === 'CRITICAL' || alert.severity === 'HIGH'
                        ? 'bg-red-950/30 border-red-500/30 text-red-200'
                        : 'bg-amber-950/30 border-amber-500/30 text-amber-200'
                      }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-center gap-1.5 font-mono text-[10px] font-bold uppercase tracking-wider">
                        <span
                          className={`w-1.5 h-1.5 rounded-full ${alert.severity === 'CRITICAL' || alert.severity === 'HIGH'
                            ? 'bg-red-400 animate-pulse'
                            : 'bg-amber-400'
                            }`}
                        />
                        <span>{alert.alert_type.replace(/_/g, ' ')}</span>
                      </div>
                      {!alert.is_acknowledged && (
                        <button
                          onClick={() => handleAcknowledgeAlert(alert.id)}
                          title="Acknowledge alert"
                          className="text-[10px] font-mono px-2 py-0.5 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
                        >
                          Ack
                        </button>
                      )}
                    </div>
                    <p className="mt-1.5 text-[11px] text-slate-300 leading-relaxed">
                      {alert.message}
                    </p>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Key Risk Drivers Summary (SHAP Attribution) */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-5 shadow-sm">
            <h3 className="text-sm font-bold font-heading text-white mb-1">Top Delay Drivers</h3>
            <p className="text-[11px] text-slate-400 mb-3 font-sans">
              Global SHAP feature attribution across synthetic benchmark projects
            </p>
            <div className="space-y-3">
              {globalDrivers.map((driver, i) => {
                const maxVal = Number(globalDrivers[0]?.mean_abs_shap) || 1;
                const attribution = Number(driver.mean_abs_shap) || 0;
                const barPct = Math.round((attribution / maxVal) * 100);

                return (
                  <div key={i} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-300 truncate pr-2">
                        {i + 1}. {driver.display_name}
                      </span>
                      <span className="font-mono text-[11px] text-amber-400 font-semibold shrink-0 tabular-nums">
                        {attribution.toFixed(3)}
                      </span>
                    </div>
                    <div className="w-full bg-slate-950 rounded-full h-1 overflow-hidden">
                      <div
                        className="bg-amber-400/80 h-full rounded-full transition-all"
                        style={{ width: `${barPct}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Asymmetrical Action Pod: GIS & What-If Simulation */}
          <div className="rounded-2xl bg-gradient-to-br from-slate-900 to-amber-950/20 border border-amber-500/20 p-5 shadow-sm">
            <div className="flex items-center gap-2 text-amber-400 mb-2">
              <Compass className="w-4 h-4" />
              <span className="text-xs font-mono font-bold uppercase">Decision Support</span>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              Explore dynamic GIS geospatial corridors or run What-If simulations to model clearance speedup impacts.
            </p>
            <div className="mt-4 flex items-center gap-2">
              <button
                onClick={() => navigate('/gis')}
                className="flex-1 py-1.5 px-3 rounded-lg bg-amber-500/10 hover:bg-amber-500/20 border border-amber-500/30 text-amber-300 text-xs font-semibold text-center transition-colors"
              >
                GIS Overlay
              </button>
              <button
                onClick={() => navigate('/analytics')}
                className="flex-1 py-1.5 px-3 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold text-center transition-colors"
              >
                Risk Analytics
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
