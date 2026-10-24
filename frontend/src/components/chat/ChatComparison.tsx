import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { CityDetail } from '../../types';
import ComparisonChart from '../compare/ComparisonChart';
import { getScoreBand, toPercent } from '../../utils/scoreBand';
import { crimeBasisNote, formatCrimeRate } from '../../utils/crime';

interface Row {
  label: string;
  hint: string;
  value: (city: CityDetail) => number;
  format: (n: number) => string;
  /** An optional second line under the value, for a figure that has two parts. */
  detail?: (city: CityDetail) => string | null;
  /** The parameter's score in points, and the most points it can earn (matches the weights in the bar chart). */
  points: (city: CityDetail) => number;
  max: number;
}

const ROWS: Row[] = [
  { label: 'Air quality (AQI)', hint: 'lower is better', value: (c) => c.metrics.aqi, format: (n) => `${n}`, points: (c) => c.score_breakdown.aqi_score, max: 30 },
  {
    label: 'Safety (crime)',
    hint: 'lower is better',
    value: (c) => c.metrics.crime_rate,
    format: (n) => `${formatCrimeRate(n)} reported`,
    detail: (c) =>
      (c.metrics.violent_crime_rate != null ? `${formatCrimeRate(c.metrics.violent_crime_rate)} violent` : null) +
      (crimeBasisNote(c.metrics.crime_basis) ? ' (approx.)' : ''),
    points: (c) => c.score_breakdown.crime_score, max: 25 },
  { label: 'Literacy', hint: 'higher is better', value: (c) => c.metrics.literacy_rate, format: (n) => `${n}%`, points: (c) => c.score_breakdown.literacy_score, max: 20 },
  { label: 'Temperature', hint: 'moderate is best', value: (c) => c.metrics.avg_temperature, format: (n) => `${n}°C`, points: (c) => c.score_breakdown.temperature_score, max: 15 },
  { label: 'Density (/km²)', hint: 'lower is better', value: (c) => c.metrics.population_density, format: (n) => n.toLocaleString('en-IN'), points: (c) => c.score_breakdown.density_score, max: 10 },
];

/**
 * Compact, phone-friendly version of the Compare page, shown under a comparison answer in chat.
 * Cities sit side by side when each column is wide enough for a name and a "25/30 · Excellent" score;
 * otherwise (three cities, or a very narrow phone) they stack as lists.
 */
const MIN_COLUMN_WIDTH = 130;

const ChatComparison: React.FC<{ cities: CityDetail[] }> = ({ cities }) => {
  const rootRef = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState<number | null>(null);

  useEffect(() => {
    const el = rootRef.current;
    if (!el) return;
    setWidth(el.clientWidth);
    const observer = new ResizeObserver(() => setWidth(el.clientWidth));
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  const stacked = cities.length > 2 || (width !== null && width / cities.length < MIN_COLUMN_WIDTH);
  const cols = { gridTemplateColumns: `repeat(${cities.length}, minmax(0, 1fr))` };

  const cityLink = (city: CityDetail, className: string) => (
    <Link
      to={`/city/${encodeURIComponent(city.name)}`}
      state={{ from: '/chat' }}
      className={`${className} font-bold text-slate-900 dark:text-white hover:text-emerald-700 dark:hover:text-emerald-400 [overflow-wrap:anywhere]`}
    >
      {city.name}
    </Link>
  );

  return (
    <div ref={rootRef} className="space-y-4">
      <div className={stacked ? 'space-y-2' : 'grid gap-2'} style={stacked ? undefined : cols}>
        {cities.map((city) => {
          const band = getScoreBand(city.metrics.livability_score);
          return stacked ? (
            <div key={city.id} className="glass-subtle rounded-xl p-3">
              {cityLink(city, 'block')}
              <div className="flex items-baseline gap-2">
                <span className={`text-2xl font-bold ${band.text}`}>{city.metrics.livability_score}</span>
                <span className="text-xs text-slate-600 dark:text-slate-300">{band.label} overall</span>
              </div>
            </div>
          ) : (
            <div key={city.id} className="glass-subtle rounded-xl p-3 text-center overflow-hidden">
              {cityLink(city, 'block')}
              <div className={`text-3xl font-bold ${band.text}`}>{city.metrics.livability_score}</div>
              <div className="text-xs text-slate-600 dark:text-slate-300">{band.label} overall</div>
            </div>
          );
        })}
      </div>

      <div className="glass-subtle rounded-xl divide-y divide-white/40 dark:divide-white/10">
        {ROWS.map((row) => {
          const values = cities.map(row.value);
          const points = cities.map(row.points);
          // The city that earns the most points wins the row, so ideal-middle rows (temperature, density) are fair too.
          const best = Math.max(...points);
          const hasWinner = new Set(points).size > 1;
          return (
            <div key={row.label} className="p-3">
              <div className="flex items-baseline justify-between gap-2 mb-1.5">
                <span className="text-sm font-semibold text-slate-800 dark:text-slate-200">{row.label}</span>
                <span className="text-xs text-slate-500 dark:text-slate-400">{row.hint}</span>
              </div>
              <div className={stacked ? 'space-y-2' : 'grid gap-2'} style={stacked ? undefined : cols}>
                {cities.map((city, i) => {
                  const isBest = hasWinner && points[i] === best;
                  const band = getScoreBand(toPercent(points[i], row.max));
                  return (
                    <div
                      key={city.id}
                      className={`rounded-lg px-3 py-1.5 ${stacked ? '' : 'text-center'} ${
                        isBest ? 'bg-green-100 dark:bg-green-900/30' : 'bg-white/40 dark:bg-white/5'
                      }`}
                    >
                      {stacked && <div className="text-xs font-medium text-slate-600 dark:text-slate-400 [overflow-wrap:anywhere]">{city.name}</div>}
                      <div className={stacked ? 'flex items-baseline justify-between gap-3' : ''}>
                        <div className={`text-sm font-semibold ${isBest ? 'text-green-800 dark:text-green-400' : 'text-slate-700 dark:text-slate-300'}`}>
                          {row.format(values[i])}
                          {isBest && <span className="sr-only"> (best)</span>}
                          {row.detail && row.detail(city) && (
                            <span className="block text-xs font-normal text-slate-500 dark:text-slate-400">{row.detail(city)}</span>
                          )}
                        </div>
                        <div className={`text-xs ${band.text}`}>
                          {points[i]}/{row.max} · {band.label}
                        </div>
                      </div>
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
