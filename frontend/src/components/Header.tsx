import React, { useState, useEffect } from 'react';
import { Bell, ShieldCheck, Database, RefreshCw, Cpu } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { alertsApi, analyticsApi } from '../services/api';
import { KPISummary } from '../types';

export const Header: React.FC = () => {
  const navigate = useNavigate();
  const [unreadAlerts, setUnreadAlerts] = useState<number>(0);
  const [modelLoaded, setModelLoaded]   = useState<boolean>(true);
  const [refreshing, setRefreshing]     = useState<boolean>(false);

  const fetchStatus = async () => {
    try {
      const kpi: KPISummary = await analyticsApi.getKPI();
      setUnreadAlerts(kpi.unacknowledged_alerts);
      const mStatus = await analyticsApi.getModelStatus();
      setModelLoaded(mStatus.loaded);
    } catch (_) { /* backend polling fallback */ }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  const handleRefresh = async () => {
    setRefreshing(true);
    await fetchStatus();
    setTimeout(() => setRefreshing(false), 600);
  };

  return (
    <header
      className="h-14 px-6 flex items-center justify-between sticky top-[30px] z-30"
      style={{
        background: 'rgba(6,10,18,0.90)',
        backdropFilter: 'blur(16px) saturate(160%)',
        borderBottom: '1px solid rgba(99,102,241,0.10)',
      }}
    >
      {/* Left status */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <span className="relative flex h-2 w-2">
            <span className="animate-orbit-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
            <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-400" />
          </span>
          <span className="text-[11px] font-mono font-semibold text-emerald-400 tracking-widest uppercase">LIVE</span>
        </div>
        <span className="text-slate-700">|</span>
        <div className="hidden sm:flex items-center gap-1.5 text-[11px] font-mono text-slate-500">
          <Database className="w-3 h-3 text-indigo-500" />
          <span>SQLite · Synthetic Demo</span>
        </div>
      </div>

      {/* Right controls */}
      <div className="flex items-center gap-3">
        {/* ML Inference Engine Status */}
        <div
          className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-lg text-[11px] font-mono"
          style={{
            background: 'rgba(10,15,30,0.80)',
            border: modelLoaded ? '1px solid rgba(16,185,129,0.20)' : '1px solid rgba(239,68,68,0.20)',
          }}
        >
          <Cpu className={`w-3.5 h-3.5 ${modelLoaded ? 'text-emerald-400' : 'text-red-400'}`} />
          <span className="text-slate-500">Engine:</span>
          <span className={modelLoaded ? 'text-emerald-300 font-semibold' : 'text-red-300'}>
            {modelLoaded ? 'v0.1.0 — Calibrated' : 'Offline'}
          </span>
        </div>

        {/* Refresh */}
        <button
          onClick={handleRefresh}
          title="Refresh intelligence telemetry"
          className="p-2 rounded-lg transition-all"
          style={{ color: '#475569' }}
          onMouseEnter={(e) => { (e.currentTarget as HTMLElement).style.color = '#f59e0b'; (e.currentTarget as HTMLElement).style.background = 'rgba(245,158,11,0.08)'; }}
          onMouseLeave={(e) => { (e.currentTarget as HTMLElement).style.color = '#475569'; (e.currentTarget as HTMLElement).style.background = 'transparent'; }}
        >
          <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin text-amber-400' : ''}`} />
        </button>

        {/* Alerts Bell */}
        <button
          id="alerts-bell-btn"
          onClick={() => navigate('/alerts')}
          className="relative p-2 rounded-lg transition-all"
          style={{ color: '#475569' }}
          onMouseEnter={(e) => { (e.currentTarget as HTMLElement).style.color = '#e2e8f0'; (e.currentTarget as HTMLElement).style.background = 'rgba(99,102,241,0.08)'; }}
          onMouseLeave={(e) => { (e.currentTarget as HTMLElement).style.color = '#475569'; (e.currentTarget as HTMLElement).style.background = 'transparent'; }}
        >
          <Bell className="w-4 h-4" />
          {unreadAlerts > 0 && (
            <span
              className="absolute -top-0.5 -right-0.5 min-w-[16px] h-4 px-1 flex items-center justify-center text-[9px] font-mono font-bold rounded-full text-white animate-pulse"
              style={{ background: '#ef4444', boxShadow: '0 0 8px rgba(239,68,68,0.50)' }}
            >
              {unreadAlerts}
            </span>
          )}
        </button>
      </div>
    </header>
  );
};
