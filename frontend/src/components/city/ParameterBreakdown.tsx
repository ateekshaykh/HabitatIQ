import React from 'react';
import { ScoreBreakdown } from '../../types';

interface ParameterBreakdownProps {
  breakdown: ScoreBreakdown;
}

const ParameterBreakdown: React.FC<ParameterBreakdownProps> = ({ breakdown }) => {
  const parameters = [
    { label: 'Air Quality (AQI)', subtitle: 'lower is better', score: breakdown.aqi_score, weight: 30, contribution: breakdown.weighted_scores.aqi },
    { label: 'Crime Rate', subtitle: 'per 100k people', score: breakdown.crime_score, weight: 25, contribution: breakdown.weighted_scores.crime },
    { label: 'Literacy Rate', subtitle: '% of population', score: breakdown.literacy_score, weight: 20, contribution: breakdown.weighted_scores.literacy },
    { label: 'Temperature', subtitle: 'average °C', score: breakdown.temperature_score, weight: 15, contribution: breakdown.weighted_scores.temperature },
    { label: 'Population Density', subtitle: 'people per km²', score: breakdown.density_score, weight: 10, contribution: breakdown.weighted_scores.density },
  ];

  return (
    <div className="glass-card overflow-hidden">
      <div className="px-6 py-4 border-b border-white/40 dark:border-white/10 bg-white/30 dark:bg-white/5">
        <h3 className="text-lg font-semibold text-slate-800 dark:text-slate-200">Score Breakdown</h3>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left text-slate-500 dark:text-slate-400">
          <thead className="text-xs text-slate-700 uppercase bg-white/30 dark:bg-white/5 dark:text-slate-300">
            <tr>
              <th scope="col" className="px-6 py-3">Parameter</th>
              <th scope="col" className="px-6 py-3 text-center">Parameter Score</th>
              <th scope="col" className="px-6 py-3 text-center">Weight</th>
              <th scope="col" className="px-6 py-3 text-center">Contribution</th>
            </tr>
          </thead>
          <tbody>
            {parameters.map((param, index) => (
              <tr key={index} className="border-b border-white/40 dark:border-white/10 hover:bg-white/40 dark:hover:bg-white/5 transition-colors">
                <th scope="row" className="px-6 py-4 font-medium text-slate-900 whitespace-nowrap dark:text-white">
                  {param.label}
                  <span className="block text-xs text-slate-500 font-normal">{param.subtitle}</span>
                </th>
                <td className="px-6 py-4 text-center">
                  <span className={`px-2 py-1 rounded-full text-xs font-bold
                    ${param.score >= 80 ? 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400' :
                      param.score >= 60 ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/30 dark:text-emerald-400' :
                      param.score >= 40 ? 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400' :
                      'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400'
                    }`}>
                    {param.score}/100
                  </span>
                </td>
                <td className="px-6 py-4 text-center">
                  {param.weight}%
                </td>
                <td className="px-6 py-4 text-center font-semibold text-emerald-700 dark:text-emerald-400">
                  +{param.contribution}
                </td>
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr className="font-semibold text-slate-900 dark:text-white bg-white/30 dark:bg-white/5">
              <th scope="row" className="px-6 py-3 text-base">Total Livability Score</th>
              <td className="px-6 py-3"></td>
              <td className="px-6 py-3 text-center">100%</td>
              <td className="px-6 py-3 text-center text-lg text-emerald-700 dark:text-emerald-400">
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
