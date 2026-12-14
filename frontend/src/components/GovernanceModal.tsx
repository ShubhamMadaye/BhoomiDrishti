import React, { useState } from 'react';
import { X, Shield, FileText, AlertTriangle, Database, Lock, Scale } from 'lucide-react';

interface GovernanceModalProps {
  isOpen: boolean;
  initialTab?: 'mandate' | 'synthetic' | 'governance';
  onClose: () => void;
}

export const GovernanceModal: React.FC<GovernanceModalProps> = ({
  isOpen,
  initialTab = 'mandate',
  onClose,
}) => {
  const [activeTab, setActiveTab] = useState<'mandate' | 'synthetic' | 'governance'>(initialTab);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
      <div className="relative w-full max-w-3xl rounded-2xl bg-slate-900 border border-slate-800 shadow-2xl overflow-hidden flex flex-col max-h-[85vh]">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-800 bg-slate-950/50">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-400">
              <Scale className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-white tracking-tight">
                System Governance & Statutory Framework
              </h2>
              <p className="text-xs text-slate-400 font-mono">
                SIH26017 Reference Compliance & Audit Protocols
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Tab Navigation */}
        <div className="flex border-b border-slate-800 px-6 bg-slate-900/50 text-xs font-medium">
          <button
            onClick={() => setActiveTab('mandate')}
            className={`py-3 px-4 border-b-2 font-mono transition-colors flex items-center gap-2 ${
              activeTab === 'mandate'
                ? 'border-amber-500 text-amber-400 font-bold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Shield className="w-3.5 h-3.5" />
            <span>Problem Mandate (SIH26017)</span>
          </button>
          <button
            onClick={() => setActiveTab('synthetic')}
            className={`py-3 px-4 border-b-2 font-mono transition-colors flex items-center gap-2 ${
              activeTab === 'synthetic'
                ? 'border-amber-500 text-amber-400 font-bold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Database className="w-3.5 h-3.5" />
            <span>Synthetic Demonstration Data</span>
          </button>
          <button
            onClick={() => setActiveTab('governance')}
            className={`py-3 px-4 border-b-2 font-mono transition-colors flex items-center gap-2 ${
              activeTab === 'governance'
                ? 'border-amber-500 text-amber-400 font-bold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Lock className="w-3.5 h-3.5" />
            <span>Model Provenance & RBAC</span>
          </button>
        </div>

        {/* Content Area */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4 text-xs text-slate-300 leading-relaxed font-sans">
          {activeTab === 'mandate' && (
            <div className="space-y-4">
              <div className="p-3.5 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-200 flex items-start gap-3">
                <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                <div className="space-y-1">
                  <p className="font-semibold text-white">
                    Decision-Support Mandate — Not Statutory Legal Instruction
                  </p>
                  <p className="text-[11px] text-amber-300/80">
                    BhoomiDrishti is an early-warning predictive system engineered for administrative triage. Risk classifications, delay probabilities, and recommended interventions assist authorized human officers and do not supersede statutory determinations under the RFCTLARR Act 2013 or state land statutes.
                  </p>
                </div>
              </div>

              <div className="space-y-2">
                <h4 className="text-sm font-semibold text-white">1. Authoritative Problem Scope</h4>
                <p>
                  Built under Smart India Hackathon 2026 Problem Statement ID <span className="font-mono text-amber-400">SIH26017</span>: <em>"Predictive Analytics System for Early Detection of Land Acquisition Delays"</em> under the sub-theme <em>AI, ML & Predictive Analytics for Infrastructure Governance and Public Administration</em>.
                </p>
              </div>

              <div className="space-y-2">
                <h4 className="text-sm font-semibold text-white">2. Administrative Escalation Hierarchy</h4>
                <p>
                  Predictions identify administrative bottleneck velocity (compensation disbursements, Section 19 declaration lag, environmental clearance pendency). Interventions generated by the system are auditable suggestions subject to sign-off by designated District Collectors and State Principal Secretaries.
                </p>
              </div>
            </div>
          )}

          {activeTab === 'synthetic' && (
            <div className="space-y-4">
              <div className="p-3.5 rounded-xl bg-slate-800/80 border border-slate-700 text-slate-200 space-y-2">
                <div className="flex items-center gap-2 text-white font-semibold">
                  <Database className="w-4 h-4 text-amber-400" />
                  <span>Permanent Synthetic Data Disclaimer</span>
                </div>
                <p className="text-[11px] text-slate-400 leading-relaxed">
                  No real operational government dataset is provided under SIH26017. All data, benchmark projects, dispute logs, and spatial parcel polygons in this prototype are generated via statistically grounded, reproducible synthetic distributions.
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2 font-mono text-[11px]">
                <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800">
                  <span className="text-slate-400 block font-semibold mb-1">GIS Coordinates</span>
                  <p className="text-slate-300">
                    Spatial coordinates reflect simulated geometric corridors for demonstration; they do not represent real-world acquired parcels.
                  </p>
                </div>
                <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800">
                  <span className="text-slate-400 block font-semibold mb-1">Model Metrics</span>
                  <p className="text-slate-300">
                    AUC (0.87) and accuracy metrics are computed code-side on synthetic test splits and indicate algorithmic calibration, not field deployment accuracy.
                  </p>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'governance' && (
            <div className="space-y-4">
              <div className="space-y-2">
                <h4 className="text-sm font-semibold text-white">Immutable Model Provenance</h4>
                <p>
                  Every predictive inference generated by BhoomiDrishti is permanently linked to an artifact version, SHA-256 model hash, timestamp, and runtime feature vector. No prediction is stored without full reproducible lineage.
                </p>
              </div>

              <div className="space-y-2">
                <h4 className="text-sm font-semibold text-white">Multi-Tenant District Isolation (RBAC)</h4>
                <p>
                  Role-based access control is enforced cryptographically on FastAPI endpoints. State officers and District Collectors are strictly isolated to their administrative jurisdictions to prevent cross-district telemetry leakage.
                </p>
              </div>

              <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800 font-mono text-[11px] text-slate-400 flex items-center justify-between">
                <span>Active Model Artifact:</span>
                <span className="text-amber-400 font-bold">xgboost_calibrated_v0.1.0</span>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-3 border-t border-slate-800 bg-slate-950/80 flex items-center justify-between text-xs text-slate-500 font-mono">
          <span>BhoomiDrishti Governance v1.0.0</span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 transition-colors"
          >
            Close Notice
          </button>
        </div>
      </div>
    </div>
  );
};
