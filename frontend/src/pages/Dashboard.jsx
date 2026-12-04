import React from 'react';
import { useAnalysis } from '../hooks/useData';
import { LoadingBlock, formatMoney } from '../components/ui';
import { KpiGrid, RatioTable, TrendPanel, SwotGrid, RiskTable, InvestmentPanel, ControllerReportPanel, CurrentEventsPanel, StrategicPanel } from '../components/panels';
import HealthGauge from '../components/HealthGauge';
import { CapitalDonut, CashFlowChart, MarginAreaChart, TrendLineChart } from '../components/Charts';

const TABS = [
  ['overzicht', 'Overzicht'],
  ['ratios', "Ratio's & Trends"],
  ['strategie', 'Strategie & Risico’s'],
  ['swot', 'SWOT & Score'],
  ['rapport', 'Controller-rapport'],
  ['speelt', 'Wat speelt er?'],
];

export default function Dashboard({ documentId, doc, onExport }) {
  const { analysis, error, loading } = useAnalysis(documentId);

  if (!documentId) {
    return (
      <div className="card flex h-64 items-center justify-center text-center text-sm text-slate-500">
        Upload een jaarverslag en selecteer het document om de analyse te bekijken.
      </div>
    );
  }
  if (loading) return <LoadingBlock message="Analyse wordt geladen…" />;
  if (error) return <p className="card text-sm text-rose-400">{error}</p>;
  if (doc && (doc.status === 'queued' || doc.status === 'processing')) {
    return (
      <div className="card flex flex-col items-center gap-3 py-10 text-center">
        <span className="h-8 w-8 animate-spin rounded-full border-2 border-teal-500 border-t-transparent" />
        <p className="text-sm font-medium text-slate-200">{doc.stage || 'Analyse wordt uitgevoerd…'}</p>
        <div className="h-1.5 w-64 overflow-hidden rounded bg-slate-700">
          <div className="h-full bg-teal-400 transition-all duration-500" style={{ width: `${Math.max(doc.progress, 5)}%` }} />
        </div>
        <p className="text-xs text-slate-500">{doc.progress}% · dit kan enkele minuten duren bij grote jaarverslagen</p>
      </div>
    );
  }
  if (doc && doc.status === 'error') {
    return <p className="card text-sm text-rose-400">Analyse mislukt: {doc.error}</p>;
  }
  if (!analysis) return null;

  const result = analysis.result;
  const latestRecord = result.financials?.[result.financials.length - 1];
  const profile = result.profile || {};

  return (
    <div className="space-y-6">
      <header className="card flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-slate-100">{profile.company_name || result.filename}</h2>
          <p className="mt-1 text-xs text-slate-500">
            {[profile.sector, profile.employees && `${profile.employees} medewerkers`, profile.countries]
              .filter(Boolean)
              .join(' · ') || result.filename}
          </p>
        </div>
        <ExportButtons documentId={documentId} onExport={onExport} />
      </header>

      {profile.main_activities || profile.strategy_mission ? (
        <section className="card">
          <h3 className="mb-2 text-sm font-semibold uppercase tracking-wider text-teal-400">Bedrijfsprofiel</h3>
          <dl className="grid grid-cols-1 gap-4 text-sm md:grid-cols-2">
            {profile.main_activities && (
              <div><dt className="text-xs text-slate-500">Hoofdactiviteiten</dt><dd className="mt-0.5 text-slate-300">{profile.main_activities}</dd></div>
            )}
            {profile.strategy_mission && (
              <div><dt className="text-xs text-slate-500">Strategie &amp; missie</dt><dd className="mt-0.5 text-slate-300">{profile.strategy_mission}</dd></div>
            )}
          </dl>
        </section>
      ) : null}

      <TabbedSections result={result} latestRecord={latestRecord} />
    </div>
  );
}

function ExportButtons({ documentId, onExport }) {
  return (
    <div className="flex flex-wrap gap-2">
      {[
        ['pdf', 'PDF-rapport'],
        ['docx', 'Word-rapport'],
        ['xlsx', 'Excel ratio’s'],
      ].map(([kind, label]) => (
        <button
          key={kind}
          type="button"
          onClick={() => {
            window.open(`/api/export/${documentId}/${kind}`, '_blank');
            onExport?.(kind);
          }}
          className="rounded-lg border border-surface-border px-3 py-1.5 text-xs font-medium text-slate-300 hover:border-teal-500/50 hover:text-teal-300"
        >
          ⬇ {label}
        </button>
      ))}
    </div>
  );
}

function TabbedSections({ result, latestRecord }) {
  const [tab, setTab] = React.useState('overzicht');
  return (
    <div className="space-y-5">
      <nav className="flex flex-wrap gap-2">
        {TABS.map(([key, label]) => (
          <button
            key={key}
            type="button"
            onClick={() => setTab(key)}
            className={`tab-btn ${tab === key ? 'tab-btn-active' : 'tab-btn-inactive'}`}
          >
            {label}
          </button>
        ))}
      </nav>

      {tab === 'overzicht' && (
        <div className="space-y-6">
          <KpiGrid kpis={result.kpis} />
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            {result.trends?.points?.length > 0 && (
              <section className="card">
                <h3 className="mb-4 text-base font-semibold text-slate-100">Omzet &amp; winstontwikkeling</h3>
                <MarginAreaChart points={result.trends.points} />
              </section>
            )}
            {latestRecord && (
              <section className="card">
                <h3 className="mb-4 text-base font-semibold text-slate-100">Vermogensstructuur</h3>
                <CapitalDonut equity={latestRecord.equity} liabilities={latestRecord.total_liabilities} />
              </section>
            )}
          </div>
          {result.trends?.points?.length > 0 && (
            <section className="card">
              <h3 className="mb-4 text-base font-semibold text-slate-100">Kasstromen</h3>
              <CashFlowChart points={result.trends.points} />
            </section>
          )}
          <TrendPanel trends={result.trends} />
        </div>
      )}

      {tab === 'ratios' && (
        <div className="space-y-6">
          <RatioTable ratios={result.ratios} />
          {result.trends?.points?.length > 0 && (
            <section className="card">
              <h3 className="mb-4 text-base font-semibold text-slate-100">Eigen vermogen vs. schulden</h3>
              <TrendLineChart
                points={result.trends.points}
                dataKeys={[
                  ['equity', 'Eigen vermogen', '#14b8a6'],
                  ['total_liabilities', 'Vreemd vermogen', '#f43f5e'],
                ]}
              />
            </section>
          )}
        </div>
      )}

      {tab === 'strategie' && (
        <div className="space-y-6">
          <section className="card">
            <h3 className="mb-4 text-base font-semibold text-slate-100">Strategische analyse</h3>
            <StrategicPanel strategic={result.strategic} />
          </section>
          <section className="card">
            <h3 className="mb-4 text-base font-semibold text-slate-100">Risicoanalyse</h3>
            <RiskTable risks={result.risks} />
          </section>
        </div>
      )}

      {tab === 'swot' && (
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
          <div className="xl:col-span-2">
            <SwotGrid swot={result.swot} />
          </div>
          <HealthGauge score={result.health_score?.total} breakdown={result.health_score?.breakdown} />
        </div>
      )}

      {tab === 'rapport' && (
        <section className="card">
          <h3 className="mb-4 text-base font-semibold text-slate-100">Controller Oordeel</h3>
          {result.controller_report ? (
            <ControllerReportPanel report={result.controller_report} />
          ) : (
            <p className="text-sm text-slate-500">Rapport niet beschikbaar.</p>
          )}
        </section>
      )}

      {tab === 'speelt' && (
        <section className="card">
          <h3 className="mb-4 text-base font-semibold text-slate-100">
            {result.current_events?.title || 'Wat speelt er momenteel binnen dit bedrijf?'}
          </h3>
          {result.current_events ? (
            <CurrentEventsPanel events={result.current_events} />
          ) : (
            <p className="text-sm text-slate-500">Deze sectie is niet beschikbaar.</p>
          )}
        </section>
      )}

      {result.investment && tab === 'overzicht' && (
        <section className="card">
          <h3 className="mb-4 text-base font-semibold text-slate-100">Investeringsanalyse</h3>
          <InvestmentPanel investment={result.investment} />
        </section>
      )}
    </div>
  );
}
