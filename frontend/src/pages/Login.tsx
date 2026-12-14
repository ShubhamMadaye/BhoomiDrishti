import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Shield, Lock, Mail, AlertCircle, Activity, Satellite, ChevronRight } from 'lucide-react';

const DEMO_ACCOUNTS = [
  { label: 'System Administrator', email: 'admin@bhoomidrishti.gov.in', pass: 'BhoomiAdmin@2026',   color: '#f59e0b', desc: 'Full ADMIN access' },
  { label: 'State Officer (MH)',   email: 'state_mh@bhoomidrishti.gov.in', pass: 'OfficerPass123!', color: '#6366f1', desc: 'Maharashtra scope' },
  { label: 'District Officer',     email: 'district1@bhoomidrishti.gov',   pass: 'District123!',    color: '#38bdf8', desc: 'Pune district scope' },
  { label: 'Field Investigator',   email: 'field1@bhoomidrishti.gov',      pass: 'Field123!',       color: '#94a3b8', desc: 'Read-only VIEWER' },
];

export const Login: React.FC = () => {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [email, setEmail]       = useState('');
  const [password, setPassword] = useState('');
  const [error, setError]       = useState<string | null>(null);
  const [loading, setLoading]   = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await login(email, password);
      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Authentication failed. Verify officer credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="min-h-screen flex flex-col justify-center items-center px-4 relative overflow-hidden"
      style={{ background: '#060a12' }}
    >
      {/* Background atmospheric glows */}
      <div
        className="absolute inset-0 pointer-events-none"
        style={{
          background:
            'radial-gradient(ellipse 80% 60% at 60% 20%, rgba(99,102,241,0.07) 0%, transparent 60%),' +
            'radial-gradient(ellipse 60% 50% at 20% 80%, rgba(245,158,11,0.06) 0%, transparent 60%)',
        }}
      />

      {/* Dot-grid texture */}
      <div
        className="absolute inset-0 pointer-events-none opacity-20"
        style={{ backgroundImage: 'radial-gradient(#1e2942 1px, transparent 1px)', backgroundSize: '28px 28px' }}
      />

      {/* SIH Demo Badge */}
      <div className="mb-6 relative z-10">
        <span
          className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-[11px] font-mono font-semibold"
          style={{
            background: 'rgba(99,102,241,0.12)',
            border: '1px solid rgba(99,102,241,0.28)',
            color: '#a5b4fc',
          }}
        >
          <Activity className="w-3 h-3" />
          SIH 2026 — Problem Statement SIH26017 — Prototype
        </span>
      </div>

      {/* Login Card */}
      <div
        className="w-full max-w-md relative z-10 animate-fade-in-up"
        style={{
          background: 'rgba(10,15,30,0.85)',
          backdropFilter: 'blur(24px) saturate(160%)',
          border: '1px solid rgba(99,102,241,0.18)',
          borderRadius: '20px',
          boxShadow: '0 32px 64px -16px rgba(0,0,0,0.80), inset 0 1px 0 rgba(255,255,255,0.04)',
        }}
      >
        <div className="p-8">
          {/* Header */}
          <div className="text-center mb-8">
            <div
              className="w-14 h-14 mx-auto rounded-2xl flex items-center justify-center mb-4"
              style={{
                background: 'linear-gradient(135deg,#f59e0b 0%,#d97706 60%,#b45309 100%)',
                boxShadow: '0 8px 32px rgba(245,158,11,0.35)',
              }}
            >
              <Satellite className="w-7 h-7 text-amber-950" />
            </div>
            <h1 className="text-2xl font-bold text-white tracking-tight">BhoomiDrishti</h1>
            <p className="text-xs text-slate-500 mt-1 font-medium">
              AI-Based Predictive Land Acquisition Risk &amp; Decision Support System
            </p>
          </div>

          {error && (
            <div
              className="mb-5 p-3.5 rounded-xl flex items-center gap-2.5 text-xs"
              style={{ background: 'rgba(239,68,68,0.10)', border: '1px solid rgba(239,68,68,0.30)', color: '#fca5a5' }}
            >
              <AlertCircle className="w-4 h-4 shrink-0 text-red-400" />
              <span>{error}</span>
            </div>
          )}

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-[10px] font-mono font-semibold tracking-widest text-slate-500 mb-1.5">
                OFFICER EMAIL
              </label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-600 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="officer@bhoomidrishti.gov.in"
                  className="w-full pl-10 pr-4 py-3 text-sm text-white placeholder-slate-600 rounded-xl transition-all outline-none"
                  style={{
                    background: 'rgba(6,10,18,0.80)',
                    border: '1px solid rgba(99,102,241,0.15)',
                  }}
                  onFocus={(e) => { e.currentTarget.style.borderColor = 'rgba(245,158,11,0.50)'; e.currentTarget.style.boxShadow = '0 0 0 3px rgba(245,158,11,0.06)'; }}
                  onBlur={(e)  => { e.currentTarget.style.borderColor = 'rgba(99,102,241,0.15)';  e.currentTarget.style.boxShadow = 'none'; }}
                />
              </div>
            </div>

            <div>
              <label className="block text-[10px] font-mono font-semibold tracking-widest text-slate-500 mb-1.5">
                PASSWORD
              </label>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-600 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••••••"
                  className="w-full pl-10 pr-4 py-3 text-sm text-white placeholder-slate-600 rounded-xl transition-all outline-none"
                  style={{
                    background: 'rgba(6,10,18,0.80)',
                    border: '1px solid rgba(99,102,241,0.15)',
                  }}
                  onFocus={(e) => { e.currentTarget.style.borderColor = 'rgba(245,158,11,0.50)'; e.currentTarget.style.boxShadow = '0 0 0 3px rgba(245,158,11,0.06)'; }}
                  onBlur={(e)  => { e.currentTarget.style.borderColor = 'rgba(99,102,241,0.15)';  e.currentTarget.style.boxShadow = 'none'; }}
                />
              </div>
            </div>

            <button
              type="submit"
              id="login-submit"
              disabled={loading}
              className="w-full mt-2 py-3 px-4 rounded-xl font-bold text-sm flex items-center justify-center gap-2 transition-all disabled:opacity-50"
              style={{
                background: 'linear-gradient(135deg,#f59e0b 0%,#d97706 100%)',
                color: '#0a0f1e',
                boxShadow: '0 4px 24px rgba(245,158,11,0.35)',
              }}
            >
              {loading ? (
                <span className="inline-block w-4 h-4 border-2 border-amber-900 border-t-transparent rounded-full animate-spin" />
              ) : (
                <>
                  <Shield className="w-4 h-4" />
                  <span>Authenticate Officer Session</span>
                  <ChevronRight className="w-4 h-4 ml-auto" />
                </>
              )}
            </button>
          </form>

          {/* Demo Quick-Access Panel */}
          <div
            className="mt-7 pt-6"
            style={{ borderTop: '1px solid rgba(99,102,241,0.12)' }}
          >
            <div className="text-[10px] font-mono tracking-widest text-slate-600 mb-3">
              QUICK ACCESS — DEMONSTRATION ACCOUNTS
            </div>
            <div className="grid grid-cols-2 gap-2">
              {DEMO_ACCOUNTS.map((acct) => (
                <button
                  key={acct.email}
                  type="button"
                  onClick={() => { setEmail(acct.email); setPassword(acct.pass); }}
                  className="p-2.5 text-left rounded-xl transition-all"
                  style={{
                    background: 'rgba(10,15,30,0.70)',
                    border: '1px solid rgba(99,102,241,0.12)',
                  }}
                  onMouseEnter={(e) => { (e.currentTarget as HTMLElement).style.borderColor = acct.color + '44'; (e.currentTarget as HTMLElement).style.background = 'rgba(15,22,40,0.90)'; }}
                  onMouseLeave={(e) => { (e.currentTarget as HTMLElement).style.borderColor = 'rgba(99,102,241,0.12)'; (e.currentTarget as HTMLElement).style.background = 'rgba(10,15,30,0.70)'; }}
                >
                  <div className="text-[11px] font-bold mb-0.5" style={{ color: acct.color }}>{acct.label}</div>
                  <div className="text-[9px] text-slate-600 truncate font-mono">{acct.email}</div>
                  <div className="text-[9px] mt-0.5" style={{ color: acct.color + 'aa' }}>{acct.desc}</div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Footer note */}
      <div className="mt-5 text-center text-[11px] text-slate-700 max-w-sm relative z-10 font-mono">
        Authorized infrastructure governance portal — enforces strict server-side RBAC and jurisdiction isolation.
      </div>
    </div>
  );
};
