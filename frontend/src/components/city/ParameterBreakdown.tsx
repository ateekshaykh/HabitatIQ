import { getScoreBand, toPercent } from '../../utils/scoreBand';
import React from 'react';
import { ScoreBreakdown } from '../../types';

interface ParameterBreakdownProps {
  breakdown: ScoreBreakdown;
}

const ParameterBreakdown: React.FC<ParameterBreakdownProps> = ({ breakdown }) => {
  // Each parameter earns points out of its weight, so convert to a percentage before showing /100 or colouring.
  const parameters = [
    { label: 'Air Quality (AQI)', subtitle: 'lower is better', score: toPercent(breakdown.aqi_score, 30), weight: 30, contribution: breakdown.weighted_scores.aqi },
    { label: 'Crime Rate', subtitle: 'per 100k people', score: toPercent(breakdown.crime_score, 25), weight: 25, contribution: breakdown.weighted_scores.crime },
    { label: 'Literacy Rate', subtitle: '% of population', score: toPercent(breakdown.literacy_score, 20), weight: 20, contribution: breakdown.weighted_scores.literacy },
    { label: 'Temperature', subtitle: 'average °C', score: toPercent(breakdown.temperature_score, 15), weight: 15, contribution: breakdown.weighted_scores.temperature },
    { label: 'Population Density', subtitle: 'people per km²', score: toPercent(breakdown.density_score, 10), weight: 10, contribution: breakdown.weighted_scores.density },
  ];

  return (
    <div className="glass-card overflow-hidden">
      <div className="px-1.5 py-3 sm:px-6 sm:py-4 border-b border-white/40 dark:border-white/10 bg-white/30 dark:bg-white/5">
        <h3 className="text-lg font-semibold text-slate-800 dark:text-slate-200">Score Breakdown</h3>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left text-slate-500 dark:text-slate-400">
          <thead className="text-xs text-slate-700 uppercase bg-white/30 dark:bg-white/5 dark:text-slate-300">
            <tr>
              <th scope="col" className="px-1.5 py-3 sm:px-6">Parameter</th>
              <th scope="col" className="px-1.5 py-3 sm:px-6 text-center"><span className="sm:hidden">Score</span><span className="hidden sm:inline">Parameter Score</span></th>
              <th scope="col" className="px-1.5 py-3 sm:px-6 text-center">Weight</th>
              <th scope="col" className="px-1.5 py-3 sm:px-6 text-center"><span className="sm:hidden">Points</span><span className="hidden sm:inline">Contribution</span></th>
            </tr>
          </thead>
          <tbody>
            {parameters.map((param, index) => (
              <tr key={index} className="border-b border-white/40 dark:border-white/10 hover:bg-white/40 dark:hover:bg-white/5 transition-colors">
                <th scope="row" className="px-1.5 py-3 sm:px-6 sm:py-4 font-medium text-slate-900 sm:whitespace-nowrap dark:text-white">
                  {param.label}
                  <span className="block text-xs text-slate-500 font-normal">{param.subtitle}</span>
                </th>
                <td className="px-1.5 py-3 sm:px-6 sm:py-4 text-center">
                  <span className={`px-2 py-1 rounded-xl sm:rounded-full text-[10px] sm:text-xs font-bold sm:whitespace-nowrap inline-block ${getScoreBand(param.score).badge}`}>
                    {param.score}/100 · {getScoreBand(param.score).label}
                  </span>
                </td>
                <td className="px-1.5 py-3 sm:px-6 sm:py-4 text-center">
                  {param.weight}%
                </td>
                <td className="px-1.5 py-3 sm:px-6 sm:py-4 text-center font-semibold text-emerald-700 dark:text-emerald-400">
                  +{param.contribution}
                </td>
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr className="font-semibold text-slate-900 dark:text-white bg-white/30 dark:bg-white/5">
              <th scope="row" className="px-1.5 py-3 sm:px-6 text-base">Total Livability Score</th>
              <td className="px-1.5 py-3 sm:px-6"></td>
              <td className="px-1.5 py-3 sm:px-6 text-center">100%</td>
              <td className="px-1.5 py-3 sm:px-6 text-center text-lg text-emerald-700 dark:text-emerald-400">
                {parameters.reduce((acc, curr) => acc + curr.contribution, 0)}
              </td>
            </tr>
          </tfoot>
        </table>
      </div>
    </div>
  );
};

export default ParameterBreakdown;
