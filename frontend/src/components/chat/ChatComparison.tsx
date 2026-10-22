import React from 'react';
import { Link } from 'react-router-dom';
import { CityDetail } from '../../types';
import ComparisonChart from '../compare/ComparisonChart';
import { getScoreBand } from '../../utils/scoreBand';

interface Row {
  label: string;
  hint: string;
  value: (city: CityDetail) => number;
  format: (n: number) => string;
  lowerIsBetter: boolean;
}

const ROWS: Row[] = [
  { label: 'Air quality (AQI)', hint: 'lower is better', value: (c) => c.metrics.aqi, format: (n) => `${n}`, lowerIsBetter: true },
  { label: 'Crime rate', hint: 'lower is better', value: (c) => c.metrics.crime_rate, format: (n) => `${n}`, lowerIsBetter: true },
  { label: 'Literacy', hint: 'higher is better', value: (c) => c.metrics.literacy_rate, format: (n) => `${n}%`, lowerIsBetter: false },
  { label: 'Temperature', hint: 'moderate is best', value: (c) => c.metrics.avg_temperature, format: (n) => `${n}°C`, lowerIsBetter: false },
  { label: 'Density (/km²)', hint: 'moderate is best', value: (c) => c.metrics.population_density, format: (n) => n.toLocaleString('en-IN'), lowerIsBetter: true },
];

// Temperature and density have an ideal middle, so only the first three rows crown a winner.
const WINNER_ROWS = 3;

/** Compact, phone-friendly version of the Compare page, shown under a comparison answer in chat. */
const ChatComparison: React.FC<{ cities: CityDetail[] }> = ({ cities }) => {
  const cols = { gridTemplateColumns: `repeat(${cities.length}, minmax(0, 1fr))` };

  return (
    <div className="space-y-4">
      <div className="grid gap-2" style={cols}>
        {cities.map((city) => {
          const band = getScoreBand(city.metrics.livability_score);
          return (
            <div key={city.id} className="glass-subtle rounded-xl p-3 text-center overflow-hidden">
              <Link
                to={`/city/${encodeURIComponent(city.name)}`}
                state={{ from: '/chat' }}
                className="block font-bold text-slate-900 dark:text-white truncate hover:text-emerald-700 dark:hover:text-emerald-400"
                title={city.name}
              >
                {city.name}
              </Link>
              <div className={`text-3xl font-bold ${band.text}`}>{city.metrics.livability_score}</div>
              <div className="text-xs text-slate-600 dark:text-slate-300">{band.label} overall</div>
            </div>
          );
        })}
      </div>

      <div className="glass-subtle rounded-xl divide-y divide-white/40 dark:divide-white/10">
        {ROWS.map((row, idx) => {
          const values = cities.map(row.value);
          const best = idx < WINNER_ROWS ? (row.lowerIsBetter ? Math.min(...values) : Math.max(...values)) : null;
          return (
            <div key={row.label} className="p-3">
              <div className="flex items-baseline justify-between gap-2 mb-1.5">
                <span className="text-sm font-semibold text-slate-800 dark:text-slate-200">{row.label}</span>
                <span className="text-xs text-slate-500 dark:text-slate-400">{row.hint}</span>
              </div>
              <div className="grid gap-2" style={cols}>
                {cities.map((city, i) => {
                  const isBest = best !== null && values[i] === best && new Set(values).size > 1;
                  return (
                    <div
                      key={city.id}
                      className={`text-center rounded-lg px-2 py-1.5 text-sm font-semibold ${
                        isBest
                          ? 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400'
                          : 'bg-white/40 dark:bg-white/5 text-slate-700 dark:text-slate-300'
                      }`}
                    >
                      {row.format(values[i])}
                      {isBest && <span className="sr-only"> (best)</span>}
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>

      <ComparisonChart cities={cities} />
    </div>
  );
};

export default ChatComparison;
