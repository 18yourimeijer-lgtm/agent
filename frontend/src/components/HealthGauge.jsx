import React from 'react';

export default function HealthGauge({ score, breakdown }) {
  if (score === null || score === undefined) return null;
  const pct = Math.max(0, Math.min(100, score)) / 100;
  const R = 70;
  const CIRC = Math.PI * R; // halve cirkel
  const color =
    score >= 70 ? '#34d399' : score >= 50 ? '#fbbf24' : '#fb7185';
  const label =
    score >= 70 ? 'Financieel gezond' : score >= 50 ? 'Redelijk' : 'Zorgwekkend';

  return (
    <div className="card">
      <h3 className="text-base font-semibold text-slate-100">Financiële Gezondheidsscore</h3>
      <div className="mt-2 flex flex-col items-center">
        <svg viewBox="0 0 180 100" className="w-56">
          <path
            d={`M 20 90 A ${R} ${R} 0 0 1 160 90`}
            fill="none"
            stroke="#1e293b"
            strokeWidth="14"
            strokeLinecap="round"
          />
          <path
            d={`M 20 90 A ${R} ${R} 0 0 1 160 90`}
            fill="none"
            stroke={color}
            strokeWidth="14"
            strokeLinecap="round"
            strokeDasharray={`${CIRC * pct} ${CIRC}`}
          />
          <text x="90" y="78" textAnchor="middle" className="fill-slate-100" fontSize="30" fontWeight="700">
            {Math.round(score)}
          </text>
          <text x="90" y="94" textAnchor="middle" fill={color} fontSize="11">
            {label}
          </text>
        </svg>
      </div>
      {breakdown && breakdown.length > 0 && (
        <ul className="mt-4 space-y-2.5">
          {breakdown.map((b) => (
            <li key={b.key}>
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-300">
                  {b.label} <span className="text-slate-500">({Math.round(b.weight * 100)}%)</span>
                </span>
                <span className="font-medium text-slate-200">{Math.round(b.score)}/100</span>
              </div>
              <div className="mt-1 h-1.5 w-full overflow-hidden rounded bg-slate-700">
                <div
                  className={`h-full rounded ${
                    b.score >= 70 ? 'bg-emerald-500' : b.score >= 50 ? 'bg-amber-500' : 'bg-rose-500'
                  }`}
                  style={{ width: `${b.score}%` }}
                />
              </div>
              <p className="mt-1 text-[11px] text-slate-500">{b.motivation}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
