import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import { DemoDataBanner } from './DemoDataBanner';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { GovernanceModal } from './GovernanceModal';

export const Layout: React.FC = () => {
  const [modalState, setModalState] = useState<{
    isOpen: boolean;
    tab: 'mandate' | 'synthetic' | 'governance';
  }>({ isOpen: false, tab: 'mandate' });

  return (
    <div className="min-h-screen text-slate-100 flex flex-col font-sans" style={{ background: 'var(--color-base)' }}>
      <DemoDataBanner />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar />
        <div className="flex-1 flex flex-col min-w-0 h-[calc(100vh-30px)] overflow-y-auto">
          <Header />
          <main className="flex-1 p-6 md:p-8 max-w-[1400px] w-full mx-auto">
            <Outlet />
          </main>

          {/* Institutional Footer */}
          <footer
            className="px-6 py-4 text-[11px] mt-auto"
            style={{ borderTop: '1px solid rgba(99,102,241,0.08)', background: 'rgba(6,10,18,0.60)', color: '#334155' }}
          >
            <div className="max-w-[1400px] mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
              <div className="flex items-center gap-2">
                <span className="w-1.5 h-1.5 rounded-full bg-amber-500/60 shrink-0" />
                <p className="font-mono text-slate-600">
                  <strong className="text-slate-500">BhoomiDrishti (SIH26017)</strong> — Decision-Support Predictive Analytics •{' '}
                  Administrative Flags Do Not Constitute Statutory Legal Determinations
                </p>
              </div>

              <div className="flex items-center gap-4 font-mono shrink-0">
                {[
                  { label: 'Statutory Mandate', tab: 'mandate' as const },
                  { label: 'Synthetic Data Notice', tab: 'synthetic' as const },
                  { label: 'Model Governance', tab: 'governance' as const },
                ].map(({ label, tab }) => (
                  <button
                    key={tab}
                    onClick={() => setModalState({ isOpen: true, tab })}
                    className="transition-colors hover:text-amber-500 underline underline-offset-4"
                    style={{ color: '#475569' }}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>
          </footer>
        </div>
      </div>

      <GovernanceModal
        isOpen={modalState.isOpen}
        initialTab={modalState.tab}
        onClose={() => setModalState({ ...modalState, isOpen: false })}
      />
    </div>
  );
};
