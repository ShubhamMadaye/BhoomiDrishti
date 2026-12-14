import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Layers,
  BarChart3,
  MapPin,
  AlertOctagon,
  CheckSquare,
  Cpu,
  History,
  Users,
  LogOut,
  Shield,
  Satellite,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const Sidebar: React.FC = () => {
  const { user, logout, hasRole } = useAuth();

  const navigation = [
    { name: 'Command Center',     href: '/',                icon: LayoutDashboard },
    { name: 'Projects Registry',  href: '/projects',        icon: Layers },
    { name: 'Analytics & Risk',   href: '/analytics',       icon: BarChart3 },
    { name: 'GIS Command Map',    href: '/gis',             icon: MapPin },
    { name: 'Risk Alerts Feed',   href: '/alerts',          icon: AlertOctagon },
    { name: 'Interventions',      href: '/interventions',   icon: CheckSquare },
    { name: 'Model Governance',   href: '/model-monitoring',icon: Cpu },
    { name: 'Audit Trail',        href: '/audit',           icon: History,  adminOnly: true },
    { name: 'User Management',    href: '/users',           icon: Users,    adminOnly: true },
  ];

  const getRoleBadgeClass = (role?: string) => {
    switch (role) {
      case 'ADMIN':            return 'bg-amber-500/15 text-amber-300 border-amber-500/30';
      case 'STATE_OFFICER':    return 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30';
      case 'DISTRICT_OFFICER': return 'bg-sky-500/15 text-sky-300 border-sky-500/30';
      default:                 return 'bg-slate-700/40 text-slate-400 border-slate-700/60';
    }
  };

  return (
    <aside
      className="w-64 flex flex-col shrink-0 h-screen sticky top-0 z-40 select-none"
      style={{
        background: 'linear-gradient(180deg, rgba(9,13,28,0.98) 0%, rgba(6,10,18,0.98) 100%)',
        borderRight: '1px solid rgba(99,102,241,0.12)',
      }}
    >
      {/* ── Platform Branding ── */}
      <div className="px-4 py-5 border-b border-indigo-500/10">
        <div className="flex items-center gap-3">
          <div
            className="w-10 h-10 rounded-xl flex items-center justify-center shrink-0"
            style={{
              background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 60%, #b45309 100%)',
              boxShadow: '0 4px 20px rgba(245,158,11,0.30), inset 0 1px 0 rgba(255,255,255,0.15)',
            }}
          >
            <Satellite className="w-5 h-5 text-amber-950" />
          </div>
          <div className="flex flex-col min-w-0">
            <div className="flex items-center gap-2">
              <span className="text-[15px] font-bold text-white tracking-tight leading-tight">BhoomiDrishti</span>
              <span
                className="text-[8px] font-mono font-bold px-1.5 py-0.5 rounded-md border shrink-0"
                style={{ background: 'rgba(99,102,241,0.15)', color: '#a5b4fc', borderColor: 'rgba(99,102,241,0.30)' }}
              >
                SIH26017
              </span>
            </div>
            <span className="text-[10px] text-slate-500 font-medium truncate">Land Risk Intelligence</span>
          </div>
        </div>
      </div>

      {/* ── Navigation ── */}
      <nav className="flex-1 px-2.5 py-4 overflow-y-auto space-y-0.5">
        <div className="px-3 pb-3 text-[9px] font-mono uppercase tracking-[0.12em] text-slate-600">
          Intelligence Modules
        </div>
        {navigation.map((item) => {
          if (item.adminOnly && !hasRole('ADMIN', 'STATE_OFFICER')) return null;
          return (
            <NavLink
              key={item.name}
              to={item.href}
              end={item.href === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-xl text-[12px] font-medium transition-all duration-200 ${
                  isActive
                    ? 'text-amber-300 font-semibold'
                    : 'text-slate-400 hover:text-slate-200'
                }`
              }
              style={({ isActive }) =>
                isActive
                  ? {
                      background:
                        'linear-gradient(135deg, rgba(245,158,11,0.12) 0%, rgba(99,102,241,0.07) 100%)',
                      border: '1px solid rgba(245,158,11,0.22)',
                      boxShadow: 'inset 0 1px 0 rgba(255,255,255,0.03), 0 0 14px rgba(245,158,11,0.06)',
                    }
                  : {
                      background: 'transparent',
                      border: '1px solid transparent',
                    }
              }
            >
              <item.icon className="w-4 h-4 shrink-0" />
              <span>{item.name}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* ── User Session Footer ── */}
      <div
        className="p-3 border-t"
        style={{ borderColor: 'rgba(99,102,241,0.10)', background: 'rgba(6,10,18,0.60)' }}
      >
        <div
          className="p-2.5 rounded-xl mb-2.5"
          style={{ background: 'rgba(10,15,30,0.80)', border: '1px solid rgba(99,102,241,0.12)' }}
        >
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2 min-w-0">
              <div
                className="w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold text-white shrink-0"
                style={{ background: 'linear-gradient(135deg,#6366f1,#8b5cf6)' }}
              >
                {user?.full_name?.charAt(0) || 'U'}
              </div>
              <div className="min-w-0">
                <div className="text-[11px] font-semibold text-white truncate">{user?.full_name}</div>
                <div className="text-[9px] text-slate-500 truncate font-mono">{user?.email}</div>
              </div>
            </div>
            <span
              className={`text-[8px] font-mono font-bold px-1.5 py-0.5 rounded-md border shrink-0 ${getRoleBadgeClass(user?.role)}`}
            >
              {user?.role}
            </span>
          </div>
          {(user?.state_scope || user?.district_scope) && (
            <div
              className="mt-2 pt-2 text-[9px] font-mono flex items-center gap-1.5"
              style={{ borderTop: '1px solid rgba(99,102,241,0.10)', color: '#475569' }}
            >
              <Shield className="w-2.5 h-2.5 shrink-0 text-indigo-600" />
              <span className="truncate">
                {[user.district_scope, user.state_scope].filter(Boolean).join(' • ')}
              </span>
            </div>
          )}
        </div>

        <button
          onClick={logout}
          className="w-full flex items-center justify-center gap-2 py-2 px-3 rounded-xl text-[11px] font-medium transition-all duration-200"
          style={{
            color: '#64748b',
            border: '1px solid transparent',
          }}
          onMouseEnter={(e) => {
            (e.currentTarget as HTMLElement).style.background = 'rgba(239,68,68,0.08)';
            (e.currentTarget as HTMLElement).style.borderColor = 'rgba(239,68,68,0.25)';
            (e.currentTarget as HTMLElement).style.color = '#fca5a5';
          }}
          onMouseLeave={(e) => {
            (e.currentTarget as HTMLElement).style.background = 'transparent';
            (e.currentTarget as HTMLElement).style.borderColor = 'transparent';
            (e.currentTarget as HTMLElement).style.color = '#64748b';
          }}
        >
          <LogOut className="w-3.5 h-3.5" />
          <span>Sign Out</span>
        </button>
      </div>
    </aside>
  );
};
