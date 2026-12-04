import React from 'react';
import { api } from '../api/client';

const STATUS_STYLES = {
  queued: 'text-slate-400 bg-white/5',
  processing: 'text-sky-300 bg-sky-500/10',
  done: 'text-emerald-300 bg-emerald-500/10',
  error: 'text-rose-300 bg-rose-500/10',
};

const STATUS_LABELS = {
  queued: 'wachtrij',
  processing: 'verwerkt',
  done: 'gereed',
  error: 'fout',
};

export default function DocumentList({ documents, selectedId, onSelect }) {
  if (documents.length === 0) {
    return <p className="text-xs text-slate-500">Nog geen documenten geüpload.</p>;
  }
  return (
    <ul className="space-y-2">
      {documents.map((doc) => (
        <li key={doc.id}>
          <button
            type="button"
            onClick={() => onSelect(doc.id)}
            className={`w-full rounded-lg border px-3 py-2.5 text-left transition-colors ${
              selectedId === doc.id
                ? 'border-accent-soft bg-accent-soft/10'
                : 'border-transparent hover:bg-white/5'
            }`}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="truncate text-sm font-medium text-slate-200">
                {doc.company_name || doc.filename}
              </span>
              <span className={`shrink-0 rounded px-1.5 py-0.5 text-[10px] uppercase ${STATUS_STYLES[doc.status]}`}>
                {STATUS_LABELS[doc.status]}
              </span>
            </div>
            <p className="mt-0.5 truncate text-xs text-slate-500">
              {doc.filename}
              {doc.health_score !== null && doc.health_score !== undefined && ` · score ${Math.round(doc.health_score)}/100`}
              {doc.verdict && ` · ${doc.verdict}`}
            </p>
            {(doc.status === 'processing' || doc.status === 'queued') && (
              <div className="mt-2 h-1 w-full overflow-hidden rounded bg-slate-700">
                <div
                  className="h-full bg-sky-400 transition-all duration-500"
                  style={{ width: `${Math.max(doc.progress, 5)}%` }}
                />
              </div>
            )}
            {doc.status === 'processing' && doc.stage && (
              <p className="mt-1 text-[11px] text-sky-300/80">{doc.stage}</p>
            )}
            {doc.status === 'error' && doc.error && (
              <p className="mt-1 text-[11px] text-rose-400" title={doc.error}>{doc.error}</p>
            )}
          </button>
        </li>
      ))}
    </ul>
  );
}

export function DocumentActions({ doc, onChanged }) {
  if (!doc) return null;
  return (
    <div className="flex gap-2">
      {doc.status === 'error' && (
        <button
          type="button"
          onClick={async () => {
            await api.reprocess(doc.id);
            onChanged?.();
          }}
          className="rounded-lg border border-surface-border px-3 py-1.5 text-xs text-slate-300 hover:bg-white/5"
        >
          Opnieuw analyseren
        </button>
      )}
      <button
        type="button"
        onClick={async () => {
          await api.deleteDocument(doc.id);
          onChanged?.();
        }}
        className="rounded-lg border border-surface-border px-3 py-1.5 text-xs text-rose-400 hover:bg-rose-500/10"
      >
        Verwijderen
      </button>
    </div>
  );
}
