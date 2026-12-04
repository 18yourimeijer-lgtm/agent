import React, { useState } from 'react';
import UploadPanel from './components/UploadPanel';
import SettingsModal from './components/SettingsModal';
import DocumentList, { DocumentActions } from './components/DocumentList';
import Dashboard from './pages/Dashboard';
import { useDocuments } from './hooks/useData';

export default function App() {
  const [selectedId, setSelectedId] = useState(null);
  const [version, setVersion] = useState(0);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const { documents, health } = useDocuments(selectedId);

  const selected = documents.find((d) => d.id === selectedId) || null;

  const onUploaded = (docs) => {
    setVersion((v) => v + 1);
    const firstOk = docs.find((d) => d.status !== 'error');
    if (firstOk) setSelectedId(firstOk.id);
  };

  return (
    <div className="flex min-h-screen">
      <aside className="sticky top-0 hidden h-screen w-80 shrink-0 flex-col gap-5 overflow-y-auto border-r border-surface-border bg-surface-raised/50 p-5 lg:flex">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-accent-soft text-lg">📊</div>
          <div className="flex-1">
            <h1 className="text-sm font-bold tracking-tight text-slate-100">YearReport Analyst</h1>
            <p className="text-[11px] text-slate-500">Finance &amp; Control AI-analyse</p>
          </div>
          <button
            type="button"
            onClick={() => setSettingsOpen(true)}
            title="AI-provider instellen (API-sleutel)"
            className={`flex h-9 w-9 items-center justify-center rounded-lg border text-base transition-colors ${
              health && !health.llm_configured
                ? 'animate-pulse border-amber-500/50 bg-amber-500/10'
                : 'border-surface-border hover:bg-white/5'
            }`}
          >
            ⚙
          </button>
        </div>

        <UploadPanel onUploaded={onUploaded} />

        <div>
          <h2 className="mb-2 text-xs font-semibold uppercase tracking-wider text-slate-400">Documenten</h2>
          <DocumentList documents={documents} selectedId={selectedId} onSelect={setSelectedId} />
        </div>

        {selected && <DocumentActions doc={selected} onChanged={() => setVersion((v) => v + 1)} />}

        <div className="mt-auto border-t border-surface-border pt-3 text-[11px] text-slate-500">
          {health ? (
            <>
              Backend <span className="text-emerald-400">online</span> · model:{' '}
              <span className="text-slate-400">{health.llm_model || 'niet ingesteld'}</span>
            </>
          ) : (
            <span className="text-rose-400">Backend offline — start de API op poort 8000</span>
          )}
        </div>
      </aside>

      <main className="min-w-0 flex-1 p-6">
        <div className="mb-5 lg:hidden">
          <div className="flex items-center justify-between">
            <h1 className="text-base font-bold text-slate-100">YearReport Analyst</h1>
            <button
              type="button"
              onClick={() => setSettingsOpen(true)}
              className="rounded-lg border border-surface-border px-3 py-1.5 text-xs text-slate-300"
            >
              ⚙ Instellingen
            </button>
          </div>
          <div className="mt-4">
            <UploadPanel onUploaded={onUploaded} />
          </div>
        </div>
        <Dashboard key={version} documentId={selectedId} doc={selected} />
      </main>

      <SettingsModal
        open={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        onSaved={() => setVersion((v) => v + 1)}
      />
    </div>
  );
}
