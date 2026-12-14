import React from 'react';
import { LucideIcon } from 'lucide-react';

interface KPIStatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  trend?: string;
  trendDirection?: 'up' | 'down' | 'neutral';
  variant?: 'default' | 'danger' | 'warning' | 'success' | 'info';
  loading?: boolean;
}

export const KPIStatCard: React.FC<KPIStatCardProps> = ({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  trendDirection = 'neutral',
  variant = 'default',
  loading = false,
}) => {
  const getVariantStyles = () => {
    switch (variant) {
      case 'danger':
        return 'border-red-500/30 bg-gradient-to-br from-red-950/40 to-slate-900/80 text-red-100';
      case 'warning':
        return 'border-amber-500/30 bg-gradient-to-br from-amber-950/40 to-slate-900/80 text-amber-100';
      case 'success':
        return 'border-emerald-500/30 bg-gradient-to-br from-emerald-950/40 to-slate-900/80 text-emerald-100';
      case 'info':
        return 'border-sky-500/30 bg-gradient-to-br from-sky-950/40 to-slate-900/80 text-sky-100';
      default:
        return 'border-slate-800 bg-gradient-to-br from-slate-900/90 to-slate-950/90 text-slate-100';
    }
  };

  const getIconColor = () => {
    switch (variant) {
      case 'danger':
        return 'text-red-400 bg-red-950/80 border-red-500/40';
      case 'warning':
        return 'text-amber-400 bg-amber-950/80 border-amber-500/40';
      case 'success':
        return 'text-emerald-400 bg-emerald-950/80 border-emerald-500/40';
      case 'info':
        return 'text-sky-400 bg-sky-950/80 border-sky-500/40';
      default:
        return 'text-slate-300 bg-slate-800/80 border-slate-700';
    }
  };

  return (
    <div
      className={`rounded-xl border p-5 shadow-lg backdrop-blur-sm transition-all duration-200 hover:translate-y-[-2px] ${getVariantStyles()}`}
    >
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider font-mono">
          {title}
        </span>
        <div className={`p-2 rounded-lg border ${getIconColor()}`}>
          <Icon className="w-5 h-5" />
        </div>
      </div>
      <div className="mt-3">
        {loading ? (
          <div className="h-8 w-24 bg-slate-800 animate-pulse rounded my-1" />
        ) : (
          <div className="text-2xl lg:text-3xl font-bold font-mono tracking-tight text-white">
            {value}
          </div>
        )}
      </div>
      {(subtitle || trend) && (
        <div className="mt-2.5 flex items-center justify-between text-xs text-slate-400 pt-2 border-t border-slate-800/60">
          <span>{subtitle}</span>
          {trend && (
            <span
              className={`font-mono font-medium ${
                trendDirection === 'up'
                  ? 'text-red-400'
                  : trendDirection === 'down'
                  ? 'text-emerald-400'
                  : 'text-slate-400'
              }`}
            >
              {trend}
            </span>
          )}
        </div>
      )}
    </div>
  );
};
