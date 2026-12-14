import React from 'react';
import { RiskCategory } from '../types';

interface RiskBadgeProps {
  category: RiskCategory | string;
  score?: number | null;
  size?: 'sm' | 'md' | 'lg';
}

export const RiskBadge: React.FC<RiskBadgeProps> = ({ category, score, size = 'md' }) => {
  const cat = (category || 'UNASSESSED').toUpperCase();

  const getStyles = () => {
    switch (cat) {
      case 'HIGH':
        return 'bg-red-950/70 border-red-500/50 text-red-300 glow-critical';
      case 'MEDIUM':
        return 'bg-amber-950/70 border-amber-500/50 text-amber-300 glow-warning';
      case 'LOW':
        return 'bg-emerald-950/70 border-emerald-500/50 text-emerald-300 glow-success';
      default:
        return 'bg-slate-800/80 border-slate-600 text-slate-400';
    }
  };

  const getDot = () => {
    switch (cat) {
      case 'HIGH':
        return 'bg-red-400 animate-pulse';
      case 'MEDIUM':
        return 'bg-amber-400';
      case 'LOW':
        return 'bg-emerald-400';
      default:
        return 'bg-slate-500';
    }
  };

  const sizeClasses = {
    sm: 'text-[10px] px-2 py-0.5 font-semibold',
    md: 'text-xs px-2.5 py-1 font-semibold',
    lg: 'text-sm px-3.5 py-1.5 font-bold',
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-md border font-mono tracking-wide ${getStyles()} ${sizeClasses[size]}`}
    >
      <span className={`w-1.5 h-1.5 rounded-full ${getDot()}`} />
      <span>{cat}</span>
      {score !== undefined && score !== null && (
        <span className="opacity-80 font-normal border-l border-current/30 pl-1.5 ml-0.5">
          {score.toFixed(1)}/100
        </span>
      )}
    </span>
  );
};
