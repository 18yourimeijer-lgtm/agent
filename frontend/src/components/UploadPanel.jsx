import React, { useRef, useState } from 'react';
import { api } from '../api/client';

export default function UploadPanel({ onUploaded }) {
  const [files, setFiles] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const inputRef = useRef(null);

  const MAX_MB = 100;

  const handleFiles = (fileList) => {
    const pdfs = Array.from(fileList).filter((f) =>
      f.name.toLowerCase().endsWith('.pdf')
    );
    const tooBig = pdfs.find((f) => f.size > MAX_MB * 1024 * 1024);
    if (tooBig) {
      setError(`'${tooBig.name}' is groter dan ${MAX_MB} MB.`);
      return;
    }
    if (pdfs.length === 0) {
      setError('Selecteer minimaal één PDF-bestand.');
      return;
    }
    setError(null);
    setFiles(pdfs);
  };

  const upload = async () => {
    if (files.length === 0) return;
    setBusy(true);
    setError(null);
    try {
      const resp = await api.upload(files);
      setFiles([]);
      if (inputRef.current) inputRef.current.value = '';
      onUploaded(resp.documents);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      className="card border-dashed"
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => {
        e.preventDefault();
        handleFiles(e.dataTransfer.files);
      }}
    >
      <div className="flex flex-col items-center gap-3 py-6 text-center">
        <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-accent-soft/20 text-2xl">📄</div>
        <div>
          <p className="font-medium text-slate-200">Sleep jaarverslagen hierheen</p>
          <p className="mt-1 text-xs text-slate-500">
            PDF tot {MAX_MB} MB · meerdere bestanden mogelijk · tekstgebaseerde PDF vereist
          </p>
        </div>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,application/pdf"
          multiple
          className="hidden"
          onChange={(e) => handleFiles(e.target.files)}
        />
        <div className="flex gap-3">
          <button
            type="button"
            onClick={() => inputRef.current?.click()}
            className="rounded-lg border border-surface-border px-4 py-2 text-sm text-slate-300 hover:bg-white/5"
          >
            Bestanden kiezen
          </button>
          <button
            type="button"
            onClick={upload}
            disabled={busy || files.length === 0}
            className="rounded-lg bg-accent-soft px-4 py-2 text-sm font-medium text-white hover:bg-accent disabled:opacity-40"
          >
            {busy ? 'Uploaden…' : `Analyseren (${files.length})`}
          </button>
        </div>
        {files.length > 0 && (
          <ul className="mt-2 w-full max-w-md space-y-1 text-left">
            {files.map((f) => (
              <li key={f.name} className="flex justify-between rounded bg-white/5 px-3 py-1.5 text-xs text-slate-400">
                <span className="truncate">{f.name}</span>
                <span>{(f.size / 1024 / 1024).toFixed(1)} MB</span>
              </li>
            ))}
          </ul>
        )}
        {error && <p className="text-sm text-rose-400">{error}</p>}
      </div>
    </div>
  );
}
