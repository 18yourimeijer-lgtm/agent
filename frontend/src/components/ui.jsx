import React from 'react';

export function KpiCard({ label, value, sub, tone = 'teal' }) {
  const tones = {
    teal: 'text-teal-300',
    sky: 'text-sky-300',
    amber: 'text-amber-300',
    rose: 'text-rose-300',
  };
  return (
    <div className="card">
      <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
      <p className={`mt-2 text-2xl font-semibold ${tones[tone]}`}>{value}</p>
      {sub && <p className="mt-1 text-xs text-slate-500">{sub}</p>}
    </div>
  );
}

export function TrafficLight({ value }) {
  const map = {
    green: ['bg-emerald-500', 'Gezond'],
    orange: ['bg-amber-500', 'Let op'],
    red: ['bg-rose-500', 'Risico'],
    unknown: ['bg-slate-600', 'n/b'],
  };
  const [color, label] = map[value] || map.unknown;
  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-slate-300">
      <span className={`h-2.5 w-2.5 rounded-full ${color}`} />
      {label}
    </span>
  );
}

export function VerdictBadge({ verdict }) {
  const map = {
    'Zeer sterk': 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40',
    Sterk: 'bg-teal-500/15 text-teal-300 border-teal-500/40',
    Gemiddeld: 'bg-amber-500/15 text-amber-300 border-amber-500/40',
    Zwak: 'bg-orange-500/15 text-orange-300 border-orange-500/40',
    Zorgwekkend: 'bg-rose-500/15 text-rose-300 border-rose-500/40',
  };
  return (
    <span className={`inline-block rounded-lg border px-3 py-1 text-sm font-semibold ${map[verdict] || map.Gemiddeld}`}>
      {verdict}
    </span>
  );
}

export function SectionCard({ title, subtitle, children, actions }) {
  return (
    <section className="card">
      <div className="mb-4 flex items-start justify-between gap-4">
        <div>
          <h3 className="text-base font-semibold text-slate-100">{title}</h3>
          {subtitle && <p className="mt-0.5 text-xs text-slate-500">{subtitle}</p>}
        </div>
        {actions}
      </div>
      {children}
    </section>
  );
}

export function BulletList({ items, tone = 'slate', icon }) {
  if (!items || items.length === 0) return <p className="text-sm text-slate-500">Geen gegevens beschikbaar.</p>;
  const tones = {
    slate: 'bg-slate-600',
    emerald: 'bg-emerald-500',
    rose: 'bg-rose-500',
    teal: 'bg-teal-500',
  };
  return (
    <ul className="space-y-2">
      {items.map((item, i) => (
        <li key={i} className="flex gap-2.5 text-sm leading-relaxed text-slate-300">
          <span className={`mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full ${tones[tone]}`} />
          <span>{icon ? `${icon} ` : ''}{item}</span>
        </li>
      ))}
    </ul>
  );
}

export function LoadingBlock({ message = 'Analyseren…' }) {
  return (
    <div className="card flex items-center gap-3 text-sm text-slate-400">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-teal-500 border-t-transparent" />
      {message}
    </div>
  );
}

export function formatMoney(v, currency = 'EUR') {
  if (v === null || v === undefined) return 'n/b';
  const abs = Math.abs(v);
  const fmt = (val, unit) =>
    `${currency} ${val.toLocaleString('nl-NL', { maximumFractionDigits: 1 })}${unit}`;
  if (abs >= 1e9) return fmt(v / 1e9, ' mld');
  if (abs >= 1e6) return fmt(v / 1e6, ' mln');
  if (abs >= 1e3) return fmt(v / 1e3, ' k');
  return fmt(v, '');
}

export function formatPct(v, digits = 1) {
  if (v === null || v === undefined) return 'n/b';
  return `${(v * 100).toFixed(digits).replace('.', ',')}%`;
}
