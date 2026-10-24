import React from 'react';
import { Link } from 'react-router-dom';
import { CityDetail } from '../../types';
import ScoreGauge from '../city/ScoreGauge';
import ProgressBar from '../shared/ProgressBar';
import { getScoreBand, toPercent } from '../../utils/scoreBand';
import { formatPopulation } from '../../utils/formatPopulation';
import { crimeBasisNote, formatCrimeRate } from '../../utils/crime';

/** Compact version of the city page, shown under a city answer in chat. */
const ChatCityCard: React.FC<{ city: CityDetail }> = ({ city }) => {
  const { metrics, score_breakdown: breakdown } = city;

  const rows = [
    { label: 'Air quality (AQI)', value: `${metrics.aqi}`, percent: toPercent(breakdown.aqi_score, 30) },
    {
      label: 'Safety (crime)',
      value: `${formatCrimeRate(metrics.crime_rate)} reported${metrics.violent_crime_rate != null ? `, ${formatCrimeRate(metrics.violent_crime_rate)} violent` : ''} /100k${crimeBasisNote(metrics.crime_basis) ? ' ~' : ''}`,
      percent: toPercent(breakdown.crime_score, 25),
    },
    { label: 'Literacy', value: `${metrics.literacy_rate}%`, percent: toPercent(breakdown.literacy_score, 20) },
    { label: 'Temperature', value: `${metrics.avg_temperature}°C`, percent: toPercent(breakdown.temperature_score, 15) },
    { label: 'Density', value: `${metrics.population_density.toLocaleString('en-IN')} /km²`, percent: toPercent(breakdown.density_score, 10) },
  ];

  return (
    <div className="space-y-4">
      {/* Stacked and centred so the name and the whole ring always fit, even on a narrow phone. */}
      <div className="glass-subtle rounded-xl p-4 flex flex-col items-center gap-3 text-center">
        <div className="w-full min-w-0 px-2">
          {/* Long names get a smaller size so they keep a margin inside the card instead of touching its edges. */}
          <div className={`font-bold text-slate-900 dark:text-white [overflow-wrap:anywhere] ${city.name.length > 12 ? 'text-base' : 'text-xl'}`}>{city.name}</div>
          <div className="text-sm text-slate-500 dark:text-slate-400">{city.state}</div>
          {metrics.population != null && (
            <div className="text-xs text-slate-500 dark:text-slate-400 mt-0.5" title="2011 Census, municipal limits">
              Population {formatPopulation(metrics.population)}
            </div>
          )}
        </div>
        <div className="shrink-0">
          <ScoreGauge score={metrics.livability_score} size={160} />
        </div>
      </div>

      <div className="glass-subtle rounded-xl divide-y divide-white/40 dark:divide-white/10">
        {rows.map((row) => {
          const band = getScoreBand(row.percent);
          return (
            <div key={row.label} className="p-3">
              <div className="flex items-baseline justify-between gap-2 mb-1.5">
                <span className="text-sm font-semibold text-slate-800 dark:text-slate-200">{row.label}</span>
                <span className="text-sm font-bold text-slate-900 dark:text-white">{row.value}</span>
              </div>
              <ProgressBar progress={row.percent} />
              <div className={`text-xs mt-1 ${band.text}`}>{row.percent}/100 · {band.label}</div>
            </div>
          );
        })}
      </div>

      {(breakdown.strengths.length > 0 || breakdown.weaknesses.length > 0) && (
        <div className="flex flex-wrap gap-2">
          {breakdown.strengths.map((s) => (
            <span key={`s-${s}`} className="text-xs px-2.5 py-1 rounded-full bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400">+ {s}</span>
          ))}
          {breakdown.weaknesses.map((w) => (
            <span key={`w-${w}`} className="text-xs px-2.5 py-1 rounded-full bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400">- {w}</span>
          ))}
        </div>
      )}

      <Link
        to={`/city/${encodeURIComponent(city.name)}`}
        state={{ from: '/chat' }}
        className="inline-flex items-center text-sm font-semibold text-emerald-700 dark:text-emerald-400 hover:underline"
      >
        View full details for {city.name} &rarr;
      </Link>
    </div>
  );
};

export default ChatCityCard;
