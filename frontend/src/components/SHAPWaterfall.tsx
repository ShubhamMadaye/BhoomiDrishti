import React from 'react';
import { RiskFactor } from '../types';
import { TrendingUp, TrendingDown, HelpCircle } from 'lucide-react';

interface SHAPWaterfallProps {
  factors: RiskFactor[];
  riskScore: number;
}

export const SHAPWaterfall: React.FC<SHAPWaterfallProps> = ({ factors, riskScore }) => {
  if (!factors || factors.length === 0) {
    return (
      <div className="p-6 text-center text-slate-400 bg-slate-900/40 rounded-xl border border-slate-800">
        Run ML prediction to generate Shapley feature attribution analysis.
      </div>
    );
  }

  const maxAbsScore = Math.max(...factors.map((f) => Math.abs(f.attribution_score)), 0.01);

  return (
    <div className="bg-slate-900/80 rounded-xl border border-slate-800 p-6 backdrop-blur-md">
      <div className="flex items-center justify-between pb-4 border-b border-slate-800 mb-6">
        <div>
          <h3 className="text-base font-semibold text-white flex items-center gap-2">
            <span>Model Explainability (Shapley Risk Attribution)</span>
            <span className="text-[10px] bg-slate-800 text-slate-300 px-2 py-0.5 rounded font-mono border border-slate-700">
              SHAP Tree Attribution
            </span>
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">
            Key factors contributing positively (increasing delay risk) or negatively (mitigating risk)
          </p>
        </div>
        <div className="text-right font-mono">
          <div className="text-xs text-slate-400">Total Project Risk</div>
          <div className="text-lg font-bold text-amber-400">{riskScore.toFixed(1)} / 100</div>
        </div>
      </div>

      <div className="space-y-4">
        {factors.map((factor, idx) => {
          const isRisk = factor.direction === 'INCREASING_RISK';
          const pct = Math.min(100, Math.round((Math.abs(factor.attribution_score) / maxAbsScore) * 100));

          return (
            <div
              key={idx}
              className="p-3.5 rounded-lg bg-slate-950/60 border border-slate-800/80 hover:border-slate-700 transition-colors"
            >
              <div className="flex items-center justify-between text-xs mb-1.5">
                <div className="flex items-center gap-2 font-medium text-slate-200">
                  <span className="w-5 h-5 rounded bg-slate-800 text-slate-400 flex items-center justify-center font-mono text-[10px]">
                    #{factor.rank}
                  </span>
                  <span>{factor.display_name}</span>
                </div>
                <div className="flex items-center gap-2 font-mono">
                  <span
                    className={`inline-flex items-center gap-1 font-semibold ${
                      isRisk ? 'text-red-400' : 'text-emerald-400'
                    }`}
                  >
                    {isRisk ? (
                      <TrendingUp className="w-3.5 h-3.5" />
                    ) : (
                      <TrendingDown className="w-3.5 h-3.5" />
                    )}
                    {isRisk ? '+' : '-'}
                    {Math.abs(factor.attribution_score).toFixed(4)}
                  </span>
                </div>
              </div>

              {/* Progress visual */}
              <div className="w-full bg-slate-900 rounded-full h-2 overflow-hidden my-2 border border-slate-800/80">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${
                    isRisk
                      ? 'bg-gradient-to-r from-amber-500 to-red-500'
                      : 'bg-gradient-to-r from-teal-500 to-emerald-400'
                  }`}
                  style={{ width: `${Math.max(5, pct)}%` }}
                />
              </div>

              <div className="text-[11px] text-slate-400 mt-1 flex items-start gap-1.5">
                <HelpCircle className="w-3.5 h-3.5 text-slate-500 shrink-0 mt-0.5" />
                <span>{factor.explanation}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
