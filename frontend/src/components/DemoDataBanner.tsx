import React from 'react';
import { AlertTriangle } from 'lucide-react';

export const DemoDataBanner: React.FC = () => (
  <div
    className="px-4 py-[7px] flex items-center justify-between sticky top-0 z-50 text-[11px]"
    style={{
      background: 'linear-gradient(90deg,rgba(20,10,0,0.95) 0%,rgba(15,12,0,0.95) 50%,rgba(20,10,0,0.95) 100%)',
      borderBottom: '1px solid rgba(245,158,11,0.22)',
      backdropFilter: 'blur(8px)',
    }}
  >
    <div className="flex items-center gap-2.5">
      <span
        className="flex items-center gap-1 font-mono font-bold px-2 py-0.5 rounded-md text-[9px] uppercase tracking-[0.12em]"
        style={{ background: 'rgba(245,158,11,0.15)', color: '#fbbf24', border: '1px solid rgba(245,158,11,0.30)' }}
      >
        <AlertTriangle className="w-2.5 h-2.5" />
        SYNTHETIC DATA
      </span>
      <span className="text-amber-200/70 font-medium">
        SIH26017 Prototype — All project records, risk scores, and GIS coordinates are synthetic demonstration data.
        Model performance is measured on synthetic test splits and does not represent real-world field accuracy.
      </span>
    </div>
    <span className="hidden md:block font-mono text-amber-600/60 shrink-0 ml-4">
      v0.1.0-synthetic-demo
    </span>
  </div>
);
