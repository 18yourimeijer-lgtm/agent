import React from 'react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { formatMoney } from './ui';

const AXIS = { stroke: '#475569', fontSize: 11 };
const TOOLTIP_STYLE = {
  backgroundColor: '#111a2e',
  border: '1px solid #1e293b',
  borderRadius: 8,
  fontSize: 12,
  color: '#e2e8f0',
};

function fmtAxis(v) {
  const abs = Math.abs(v);
  if (abs >= 1e9) return `${(v / 1e9).toFixed(1)} mld`;
  if (abs >= 1e6) return `${(v / 1e6).toFixed(0)} mln`;
  if (abs >= 1e3) return `${(v / 1e3).toFixed(0)} k`;
  return v;
}

export function TrendLineChart({ points, dataKeys, height = 280 }) {
  const data = (points || []).map((p) => ({
    jaar: p.fiscal_year,
    ...p,
  }));
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: 8 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
        <XAxis dataKey="jaar" {...AXIS} />
        <YAxis {...AXIS} tickFormatter={fmtAxis} width={70} />
        <Tooltip
          contentStyle={TOOLTIP_STYLE}
          formatter={(value, name) => [formatMoney(value), name]}
        />
        <Legend wrapperStyle={{ fontSize: 12 }} />
        {dataKeys.map(([key, name, color]) => (
          <Line key={key} type="monotone" dataKey={key} name={name} stroke={color} strokeWidth={2} dot={{ r: 3 }} />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}

export function CashFlowChart({ points, height = 280 }) {
  const data = (points || []).map((p) => ({ jaar: p.fiscal_year, ...p }));
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: 8 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
        <XAxis dataKey="jaar" {...AXIS} />
        <YAxis {...AXIS} tickFormatter={fmtAxis} width={70} />
        <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v, name) => [formatMoney(v), name]} />
        <Legend wrapperStyle={{ fontSize: 12 }} />
        <Bar dataKey="operating_cash_flow" name="Operationele kasstroom" fill="#14b8a6" radius={[4, 4, 0, 0]} />
        <Bar dataKey="free_cash_flow" name="Vrije kasstroom" fill="#38bdf8" radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

export function CapitalDonut({ equity, liabilities }) {
  const data = [
    { name: 'Eigen vermogen', value: equity ?? 0, color: '#14b8a6' },
    { name: 'Vreemd vermogen', value: liabilities ?? 0, color: '#f43f5e' },
  ].filter((d) => d.value > 0);

  if (data.length === 0) {
    return <p className="text-sm text-slate-500">Geen vermogensgegevens beschikbaar.</p>;
  }
  const total = data.reduce((s, d) => s + d.value, 0);
  return (
    <div>
      <ResponsiveContainer width="100%" height={220}>
        <PieChart>
          <Pie data={data} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={3}>
            {data.map((d) => (
              <Cell key={d.name} fill={d.color} />
            ))}
          </Pie>
          <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v, name) => [`${formatMoney(v)} (${(v / total * 100).toFixed(1)}%)`, name]} />
        </PieChart>
      </ResponsiveContainer>
      <div className="mt-2 flex justify-center gap-6 text-xs">
        {data.map((d) => (
          <span key={d.name} className="flex items-center gap-1.5 text-slate-300">
            <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: d.color }} />
            {d.name}
          </span>
        ))}
      </div>
    </div>
  );
}

export function MarginAreaChart({ points, height = 280 }) {
  const data = (points || []).map((p) => ({
    jaar: p.fiscal_year,
    Winst: p.net_income,
    Omzet: p.revenue,
  }));
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: 8 }}>
        <defs>
          <linearGradient id="gRevenue" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#38bdf8" stopOpacity={0.35} />
            <stop offset="100%" stopColor="#38bdf8" stopOpacity={0.02} />
          </linearGradient>
          <linearGradient id="gProfit" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#34d399" stopOpacity={0.35} />
            <stop offset="100%" stopColor="#34d399" stopOpacity={0.02} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
        <XAxis dataKey="jaar" {...AXIS} />
        <YAxis {...AXIS} tickFormatter={fmtAxis} width={70} />
        <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v, name) => [formatMoney(v), name]} />
        <Legend wrapperStyle={{ fontSize: 12 }} />
        <Area type="monotone" dataKey="Omzet" stroke="#38bdf8" fill="url(#gRevenue)" strokeWidth={2} />
        <Area type="monotone" dataKey="Winst" stroke="#34d399" fill="url(#gProfit)" strokeWidth={2} />
      </AreaChart>
    </ResponsiveContainer>
  );
}
