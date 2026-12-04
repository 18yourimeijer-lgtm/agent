import React, { useEffect, useState } from 'react';
import { api } from '../api/client';

const PRESETS = [
  { label: 'Mistral', base: 'https://api.mistral.ai/v1', model: 'mistral-large-latest' },
  { label: 'OpenAI', base: 'https://api.openai.com/v1', model: 'gpt-4o-mini' },
  { label: 'Groq (gratis tier)', base: 'https://api.groq.com/openai/v1', model: 'llama-3.3-70b-versatile' },
  { label: 'OpenRouter', base: 'https://openrouter.ai/api/v1', model: 'openai/gpt-4o-mini' },
];

export default function SettingsModal({ open, onClose, onSaved }) {
  const [settings, setSettings] = useState(null);
  const [apiKey, setApiKey] = useState('');
  const [baseUrl, setBaseUrl] = useState('');
  const [model, setModel] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!open) return undefined;
    api
      .getLlmSettings()
      .then((s) => {
        setSettings(s);
        setBaseUrl(s.base_url || '');
        setModel(s.model || '');
      })
      .catch((e) => setError(e.message));
    return undefined;
  }, [open]);

  if (!open) return null;

  const save = async () => {
    setSaving(true);
    setError(null);
    try {
      const payload = { base_url: baseUrl, model };
      if (apiKey.trim()) payload.api_key = apiKey.trim();
      const s = await api.saveLlmSettings(payload);
      setSettings(s);
      setApiKey('');
      onSaved?.(s);
      onClose();
    } catch (e) {
      setError(e.message);
    } finally {
      setSaving(false);
    }
  };

  const reset = async () => {
    setSaving(true);
    try {
      const s = await api.resetLlmSettings();
      setSettings(s);
      onSaved?.(s);
      onClose();
    } catch (e) {
      setError(e.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4" onClick={onClose}>
      <div className="card w-full max-w-lg !bg-surface-raised" onClick={(e) => e.stopPropagation()}>
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-100">⚙ Instellingen — AI-provider</h3>
          <button type="button" onClick={onClose} className="text-slate-400 hover:text-slate-200">✕</button>
        </div>

        <p className="mb-4 text-xs leading-relaxed text-slate-400">
          Plak hier je API-sleutel. De sleutel wordt op de server bewaard en nooit getoond.
          Kies hierboven een provider of vul handmatig in.
        </p>

        <div className="mb-4 grid grid-cols-2 gap-2">
          {PRESETS.map((p) => (
            <button
              key={p.label}
              type="button"
              onClick={() => {
                setBaseUrl(p.base);
                setModel(p.model);
              }}
              className={`rounded-lg border px-3 py-2 text-xs text-left transition-colors ${
                baseUrl === p.base
                  ? 'border-accent-soft bg-accent-soft/10 text-teal-300'
                  : 'border-surface-border text-slate-300 hover:bg-white/5'
              }`}
            >
              <span className="block font-medium">{p.label}</span>
              <span className="block truncate text-[10px] text-slate-500">{p.model}</span>
            </button>
          ))}
        </div>

        <label className="mb-1 block text-xs font-medium text-slate-400">API-sleutel</label>
        <input
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
          placeholder={settings?.has_custom_key ? '•••••••• (opgeslagen — laat leeg om te behouden)' : 'plak hier je sleutel'}
          className="mb-3 w-full rounded-lg border border-surface-border bg-white/5 px-3 py-2 text-sm text-slate-200 placeholder-slate-500 focus:border-teal-500 focus:outline-none"
        />

        <label className="mb-1 block text-xs font-medium text-slate-400">API-basis-URL</label>
        <input
          type="text"
          value={baseUrl}
          onChange={(e) => setBaseUrl(e.target.value)}
          className="mb-3 w-full rounded-lg border border-surface-border bg-white/5 px-3 py-2 text-sm text-slate-200 focus:border-teal-500 focus:outline-none"
        />

        <label className="mb-1 block text-xs font-medium text-slate-400">Model</label>
        <input
          type="text"
          value={model}
          onChange={(e) => setModel(e.target.value)}
          className="mb-4 w-full rounded-lg border border-surface-border bg-white/5 px-3 py-2 text-sm text-slate-200 focus:border-teal-500 focus:outline-none"
        />

        {settings && (
          <p className={`mb-3 text-xs ${settings.configured ? 'text-emerald-400' : 'text-amber-400'}`}>
            {settings.configured
              ? `✓ Geconfigureerd — model: ${settings.model}${settings.has_custom_key ? ' (eigen sleutel)' : ' (serveromgeving)'}`
              : '⚠ Nog niet geconfigureerd — uploads zijn geblokkeerd totdat je een sleutel invult.'}
          </p>
        )}
        {error && <p className="mb-3 text-xs text-rose-400">{error}</p>}

        <div className="flex justify-between">
          {settings?.has_custom_key ? (
            <button
              type="button"
              onClick={reset}
              disabled={saving}
              className="rounded-lg border border-surface-border px-3 py-2 text-xs text-rose-400 hover:bg-rose-500/10"
            >
              Opslaan sleutel wissen
            </button>
          ) : <span />}
          <div className="flex gap-2">
            <button type="button" onClick={onClose} className="rounded-lg border border-surface-border px-4 py-2 text-sm text-slate-300 hover:bg-white/5">
              Annuleren
            </button>
            <button
              type="button"
              onClick={save}
              disabled={saving}
              className="rounded-lg bg-accent-soft px-4 py-2 text-sm font-medium text-white hover:bg-accent disabled:opacity-40"
            >
              {saving ? 'Opslaan…' : 'Opslaan'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
