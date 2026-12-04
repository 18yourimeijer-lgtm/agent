import React from 'react';
import { VerdictBadge, BulletList, formatPct, formatMoney } from './ui';

export function KpiGrid({ kpis }) {
  if (!kpis || kpis.length === 0) return <p className="text-sm text-slate-500">Geen KPI's beschikbaar.</p>;
  return (
    <div className="grid grid-cols-2 gap-4 md:grid-cols-3 xl:grid-cols-5">
      {kpis.map((k) => (
        <div key={k.key} className="card !p-4">
          <p className="text-[11px] uppercase tracking-wide text-slate-400">{k.label}</p>
          <p className="mt-1.5 text-lg font-semibold text-teal-300">{formatMoney(k.value, k.unit)}</p>
          {k.fiscal_year && <p className="mt-0.5 text-[11px] text-slate-500">Boekjaar {k.fiscal_year}</p>}
        </div>
      ))}
    </div>
  );
}

export function RatioTable({ ratios }) {
  if (!ratios || ratios.length === 0) return <p className="text-sm text-slate-500">Geen ratio's berekend.</p>;
  const categories = [
    ['liquiditeit', 'Liquiditeit'],
    ['solvabiliteit', 'Solvabiliteit'],
    ['rentabiliteit', 'Rentabiliteit'],
  ];
  return (
    <div className="space-y-6">
      {categories.map(([cat, label]) => {
        const rows = ratios.filter((r) => r.category === cat);
        if (rows.length === 0) return null;
        return (
          <div key={cat}>
            <h4 className="mb-2 text-xs font-semibold uppercase tracking-wider text-teal-400">{label}</h4>
            <div className="overflow-x-auto rounded-lg border border-surface-border">
              <table className="w-full text-left text-sm">
                <thead className="bg-white/5 text-xs uppercase text-slate-400">
                  <tr>
                    <th className="px-4 py-2.5">Ratio</th>
                    <th className="px-4 py-2.5">Waarde</th>
                    <th className="px-4 py-2.5">Normwaarde</th>
                    <th className="px-4 py-2.5">Signaal</th>
                    <th className="px-4 py-2.5">Uitleg</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-surface-border">
                  {rows.map((r) => (
                    <tr key={`${r.key}-${r.fiscal_year}`} className="hover:bg-white/[0.03]">
                      <td className="px-4 py-3 font-medium text-slate-200">{r.label}</td>
                      <td className="px-4 py-3 font-mono text-teal-300">
                        {r.value === null ? 'n/b' : r.unit === 'x' ? `${r.value.toFixed(2)}x` : formatPct(r.value)}
                      </td>
                      <td className="px-4 py-3 text-xs text-slate-400">{r.norm}</td>
                      <td className="px-4 py-3"><TrafficDot value={r.traffic_light} /></td>
                      <td className="max-w-sm px-4 py-3 text-xs text-slate-400">{r.explanation}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        );
      })}
    </div>
  );
}

function TrafficDot({ value }) {
  const map = { green: 'bg-emerald-500', orange: 'bg-amber-500', red: 'bg-rose-500', unknown: 'bg-slate-600' };
  const labels = { green: 'Gezond', orange: 'Let op', red: 'Risico', unknown: 'n/b' };
  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-slate-300">
      <span className={`h-2.5 w-2.5 rounded-full ${map[value]}`} />
      {labels[value]}
    </span>
  );
}

export function TrendPanel({ trends }) {
  if (!trends || !trends.metrics) return null;
  const arrows = { up: '▲', down: '▼', stable: '▬', unknown: '•' };
  const colors = { up: 'text-emerald-400', down: 'text-rose-400', stable: 'text-slate-400', unknown: 'text-slate-500' };
  return (
    <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
      {trends.metrics.map((m) => (
        <div key={m.key} className="rounded-lg border border-surface-border bg-white/[0.02] px-4 py-3">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-slate-200">{m.label}</span>
            <span className={`text-sm font-semibold ${colors[m.direction]}`}>
              {arrows[m.direction]} {m.change_pct === null || m.change_pct === undefined ? 'n/b' : formatPct(m.change_pct)}
            </span>
          </div>
          <p className="mt-1 text-xs text-slate-500">{m.interpretation}</p>
        </div>
      ))}
    </div>
  );
}

export function SwotGrid({ swot }) {
  if (!swot) return null;
  const quadrants = [
    ['Strengths', swot.strengths, 'border-emerald-500/30 bg-emerald-500/[0.04]', 'text-emerald-300', 'emerald'],
    ['Weaknesses', swot.weaknesses, 'border-rose-500/30 bg-rose-500/[0.04]', 'text-rose-300', 'rose'],
    ['Opportunities', swot.opportunities, 'border-sky-500/30 bg-sky-500/[0.04]', 'text-sky-300', 'teal'],
    ['Threats', swot.threats, 'border-amber-500/30 bg-amber-500/[0.04]', 'text-amber-300', 'slate'],
  ];
  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
      {quadrants.map(([title, items, cardCls, textCls, tone]) => (
        <div key={title} className={`rounded-xl border p-5 ${cardCls}`}>
          <h4 className={`mb-3 text-sm font-semibold uppercase tracking-wider ${textCls}`}>{title}</h4>
          <BulletList items={items} tone={tone} />
        </div>
      ))}
    </div>
  );
}

export function RiskTable({ risks }) {
  if (!risks || risks.length === 0)
    return <p className="text-sm text-slate-500">Er zijn geen risico's in het jaarverslag geïdentificeerd.</p>;
  const probColor = { Laag: 'bg-emerald-500/15 text-emerald-300', Middel: 'bg-amber-500/15 text-amber-300', Hoog: 'bg-rose-500/15 text-rose-300' };
  return (
    <div className="overflow-x-auto rounded-lg border border-surface-border">
      <table className="w-full text-left text-sm">
        <thead className="bg-white/5 text-xs uppercase text-slate-400">
          <tr>
            <th className="px-4 py-2.5">Categorie</th>
            <th className="px-4 py-2.5">Beschrijving</th>
            <th className="px-4 py-2.5">Kans</th>
            <th className="px-4 py-2.5">Impact</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-surface-border">
          {risks.map((r, i) => (
            <tr key={i} className="hover:bg-white/[0.03]">
              <td className="whitespace-nowrap px-4 py-3 text-xs font-medium text-teal-300">{r.category}</td>
              <td className="px-4 py-3 text-slate-300">{r.description}</td>
              <td className="px-4 py-3">
                <span className={`rounded px-2 py-0.5 text-xs ${probColor[r.probability] || 'bg-white/5 text-slate-300'}`}>{r.probability}</span>
              </td>
              <td className="px-4 py-3">
                <span className={`rounded px-2 py-0.5 text-xs ${probColor[r.impact] || 'bg-white/5 text-slate-300'}`}>{r.impact}</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function InvestmentPanel({ investment }) {
  if (!investment) return null;
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center gap-4">
        <span className="text-sm text-slate-400">Eindbeoordeling:</span>
        <VerdictBadge verdict={investment.verdict} />
        <p className="text-sm text-slate-400">{investment.verdict_rationale}</p>
      </div>
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/[0.04] p-4">
          <h4 className="mb-2 text-sm font-semibold text-emerald-300">Positieve signalen</h4>
          <BulletList items={investment.positive_signals} tone="emerald" />
        </div>
        <div className="rounded-xl border border-rose-500/30 bg-rose-500/[0.04] p-4">
          <h4 className="mb-2 text-sm font-semibold text-rose-300">Negatieve signalen</h4>
          <BulletList items={investment.negative_signals} tone="rose" />
        </div>
        <div className="rounded-xl border border-amber-500/30 bg-amber-500/[0.04] p-4">
          <h4 className="mb-2 text-sm font-semibold text-amber-300">Belangrijkste aandachtspunten</h4>
          <BulletList items={investment.key_considerations} tone="slate" />
        </div>
      </div>
    </div>
  );
}

export function ControllerReportPanel({ report }) {
  if (!report) return null;
  return (
    <article className="prose-invert max-w-none space-y-5 text-sm leading-relaxed text-slate-300">
      <div className="rounded-lg border-l-4 border-teal-500 bg-white/[0.03] p-4">
        <h4 className="mb-1 text-xs font-semibold uppercase tracking-wider text-teal-300">Samenvatting</h4>
        <p>{report.summary}</p>
      </div>
      {report.sections.map((s) => (
        <section key={s.heading}>
          <h4 className="mb-1 text-base font-semibold text-slate-100">{s.heading}</h4>
          <p className="whitespace-pre-line">{s.content}</p>
        </section>
      ))}
      {report.word_count && (
        <p className="text-xs text-slate-500">≈ {report.word_count} woorden · HBO Finance &amp; Control-stijl</p>
      )}
    </article>
  );
}

export function CurrentEventsPanel({ events }) {
  if (!events) return null;
  const blocks = [
    ['Belangrijkste gebeurtenissen', events.key_events],
    ['Organisatorische veranderingen', events.organisational_changes],
    ['Fusies en overnames', events.m_and_a],
    ['Investeringsprojecten', events.investment_projects],
    ['Duurzaamheidsinitiatieven', events.sustainability_initiatives],
    ['Bedreigingen vanuit de markt', events.market_threats],
    ['Verwachte toekomstige ontwikkelingen', events.expected_developments],
  ].filter(([, items]) => items && items.length > 0);

  return (
    <div className="space-y-6">
      {blocks.length > 0 && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {blocks.map(([title, items]) => (
            <div key={title} className="rounded-lg border border-surface-border bg-white/[0.02] p-4">
              <h4 className="mb-2 text-sm font-semibold text-slate-200">{title}</h4>
              <BulletList items={items} tone="teal" />
            </div>
          ))}
        </div>
      )}
      {events.management_summary && (
        <div className="rounded-xl border border-teal-500/30 bg-teal-500/[0.04] p-5">
          <h4 className="mb-2 text-sm font-semibold uppercase tracking-wider text-teal-300">Managementsamenvatting (max. 1 A4)</h4>
          <p className="whitespace-pre-line text-sm leading-relaxed text-slate-300">{events.management_summary}</p>
        </div>
      )}
    </div>
  );
}

export function StrategicPanel({ strategic }) {
  if (!strategic) return null;
  const blocks = [
    ['Belangrijkste ontwikkelingen', strategic.key_developments],
    ['Waar investeert het bedrijf in?', strategic.investments],
    ['Welke markten groeien?', strategic.growth_markets],
    ['Belangrijke producten/diensten', strategic.key_products_services],
    ['Uitdagingen volgens management', strategic.management_challenges],
  ];
  return (
    <div className="space-y-5">
      {strategic.ceo_statement_summary && (
        <blockquote className="rounded-lg border-l-4 border-teal-500 bg-white/[0.03] p-4 text-sm italic text-slate-300">
          “{strategic.ceo_statement_summary}”
          <footer className="mt-1 text-xs not-italic text-slate-500">— samengevat uit het CEO-statement</footer>
        </blockquote>
      )}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {blocks.map(([title, items]) => (
          <div key={title} className="rounded-lg border border-surface-border bg-white/[0.02] p-4">
            <h4 className="mb-2 text-sm font-semibold text-slate-200">{title}</h4>
            <BulletList items={items} tone="teal" />
          </div>
        ))}
      </div>
    </div>
  );
}
