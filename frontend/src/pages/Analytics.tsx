import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  TrendingUp,
  Activity,
  Layers,
  Shield,
  Clock,
  ChevronRight,
} from 'lucide-react';
import { analyticsApi } from '../services/api';
import { KPISummary, RiskDistributionItem, TrendItem, GlobalDriver } from '../types';
import { KPIStatCard } from '../components/KPIStatCard';

export const Analytics: React.FC = () => {
  const [kpi, setKpi] = useState<KPISummary | null>(null);
  const [distribution, setDistribution] = useState<RiskDistributionItem[]>([]);
  const [trends, setTrends] = useState<TrendItem[]>([]);
  const [globalDrivers, setGlobalDrivers] = useState<GlobalDriver[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        setLoading(true);
        const [kpiData, distData, trendData, driversData] = await Promise.all([
          analyticsApi.getKPI(),
          analyticsApi.getRiskDistribution(),
          analyticsApi.getTrends(6),
          analyticsApi.getGlobalDrivers(10),
        ]);
        setKpi(kpiData);
        setDistribution(distData);
        setTrends(trendData);
        setGlobalDrivers(driversData.drivers);
      } catch (err) {
        console.error('Failed to load analytics:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchAnalytics();
  }, []);

  const maxAttribution = Math.max(
    ...globalDrivers.map((d) => Number(d.mean_abs_shap) || 0),
    0.01
  );
  return (
    <div className="space-y-8">
      {/* Title */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-800">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
            <BarChart3 className="w-6 h-6 text-amber-500" />
            <span>Infrastructure Risk Analytics & Trends</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Systemic delay factor decomposition, probability trajectories, and cross-state metrics
          </p>
        </div>
        <div className="flex items-center gap-2 font-mono text-xs text-amber-400/90 bg-amber-500/10 px-3 py-1.5 rounded-lg border border-amber-500/30">
          <Shield className="w-3.5 h-3.5 text-amber-500" />
          <span>Evaluation on Synthetic Demo Baseline</span>
        </div>
      </div>

      {/* KPI Overview */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPIStatCard
          title="Monitored Projects"
          value={kpi?.total_projects ?? 0}
          subtitle="Active land acquisition tracks"
          icon={Layers}
          variant="default"
          loading={loading}
        />
        <KPIStatCard
          title="Mean Delay Probability"
          value={`${kpi?.avg_delay_probability ? (kpi.avg_delay_probability * 100).toFixed(1) : '0'}%`}
          subtitle="Calibrated sigmoid likelihood"
          icon={Activity}
          variant="warning"
          loading={loading}
        />
        <KPIStatCard
          title="System Risk Index"
          value={`${kpi?.avg_risk_score ? kpi.avg_risk_score.toFixed(1) : '0.0'}/100`}
          subtitle="Weighted across all states"
          icon={TrendingUp}
          variant="danger"
          loading={loading}
        />
        <KPIStatCard
          title="High Risk Fraction"
          value={`${kpi?.total_projects ? Math.round((kpi.high_risk_count / kpi.total_projects) * 100) : 0}%`}
          subtitle={`${kpi?.high_risk_count ?? 0} critical bottlenecks`}
          icon={Clock}
          variant="danger"
          loading={loading}
        />
      </div>

      {globalDrivers.map((driver, index) => {
        const attribution = Number(driver.mean_abs_shap) || 0;
        const widthPct =
          maxAttribution > 0
            ? Math.round((attribution / maxAttribution) * 100)
            : 0;

        return (
          <div key={index} className="space-y-1.5">
            <div className="flex items-center justify-between text-xs">
              <div className="flex items-center gap-2 font-medium text-slate-200">
                <span>{driver.feature}</span>
              </div>

              <span className="font-mono text-xs font-bold text-amber-400">
                {attribution.toFixed(4)}
              </span>
            </div>

            <div className="w-full bg-slate-950 rounded-full h-2.5 overflow-hidden border border-slate-800">
              <div
                className="h-full rounded-full bg-gradient-to-r from-amber-500 via-amber-600 to-red-500 transition-all duration-500"
                style={{ width: `${Math.max(5, widthPct)}%` }}
              />
            </div>
          </div>
        );
      })}
      {/* Monthly Risk Trend Progression */}
      <div className="bg-slate-900/80 rounded-2xl border border-slate-800 p-6 backdrop-blur-xl shadow-xl">
        <div className="flex items-center justify-between pb-4 border-b border-slate-800 mb-6">
          <div>
            <h2 className="text-base font-bold text-white">Monthly Risk Score Trajectory</h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Average prediction score trend over time
            </p>
          </div>
        </div>

        {trends.length === 0 ? (
          <div className="p-8 text-center text-slate-500 text-xs font-mono">
            No historical monthly trend slices available.
          </div>
        ) : (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            {trends.map((t, idx) => (
              <div
                key={idx}
                className="p-4 rounded-xl bg-slate-950/70 border border-slate-800 text-center"
              >
                <div className="text-[11px] font-mono text-slate-400">{t.month}</div>
                <div className="text-xl font-bold font-mono text-amber-400 mt-1">
                  {t.avg_risk_score.toFixed(1)}
                </div>
                <div className="text-[10px] text-slate-500 font-mono mt-0.5">
                  {t.prediction_count} assessments
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
