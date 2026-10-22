import React from 'react';
import { Link } from 'react-router-dom';
import { CityDetail } from '../../types';
import { getScoreBand, toPercent } from '../../utils/scoreBand';

interface ComparisonTableProps {
  cities: CityDetail[];
}

const ComparisonTable: React.FC<ComparisonTableProps> = ({ cities }) => {
  // Colour reflects how much of the parameter's maximum was earned (30/30 is excellent, not a low number).
  const pointsBadge = (points: number, max: number) => {
    const band = getScoreBand(toPercent(points, max));
    return { className: band.badge, label: band.label };
  };

  return (
    <div className="glass-card overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left text-slate-500 dark:text-slate-400">
          <thead className="text-xs text-slate-700 uppercase bg-white/30 dark:bg-white/5 dark:text-slate-300">
            <tr>
              <th scope="col" className="px-1.5 py-3 sm:px-6 sm:py-4">Parameter</th>
              {cities.map(city => (
                <th key={city.id} scope="col" className="px-1.5 py-3 sm:px-6 sm:py-4 text-center text-sm sm:text-lg">
                  <Link to={`/city/${encodeURIComponent(city.name)}`} className="hover:text-emerald-700 dark:hover:text-emerald-400 transition-colors">
                    {city.name}
                  </Link>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr className="border-b border-white/40 dark:border-white/10 hover:bg-white/40 dark:hover:bg-white/5">
              <th scope="row" className="px-1.5 py-3 sm:px-6 sm:py-4 text-xs sm:text-sm font-medium text-slate-900 sm:whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3  rounded-full mr-2 shrink-0 hidden sm:block"></span>
                Air Quality (AQI)
                <span className="hidden sm:inline text-xs text-slate-500 ml-1" title="Lower is better. 0-50 = Good, 51-100 = Moderate, 101-150 = Unhealthy for sensitive groups">(lower is better)</span>
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-1.5 py-3 sm:px-6 sm:py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.aqi}</span>
                    <span className={`text-[10px] sm:text-xs px-2 py-0.5 rounded-xl sm:rounded-full mt-1 ${pointsBadge(city.score_breakdown.aqi_score, 30).className}`}>
                      {city.score_breakdown.aqi_score}/30<span className="hidden sm:inline"> pts</span> · {pointsBadge(city.score_breakdown.aqi_score, 30).label}
                    </span>
                  </div>
                </td>
              ))}
            </tr>
            <tr className="border-b border-white/40 dark:border-white/10 hover:bg-white/40 dark:hover:bg-white/5">
              <th scope="row" className="px-1.5 py-3 sm:px-6 sm:py-4 text-xs sm:text-sm font-medium text-slate-900 sm:whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3  rounded-full mr-2 shrink-0 hidden sm:block"></span>
                Temperature
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-1.5 py-3 sm:px-6 sm:py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.avg_temperature}°C</span>
                    <span className={`text-[10px] sm:text-xs px-2 py-0.5 rounded-xl sm:rounded-full mt-1 ${pointsBadge(city.score_breakdown.temperature_score, 15).className}`}>
                      {city.score_breakdown.temperature_score}/15<span className="hidden sm:inline"> pts</span> · {pointsBadge(city.score_breakdown.temperature_score, 15).label}
                    </span>
                  </div>
                </td>
              ))}
            </tr>
            <tr className="border-b border-white/40 dark:border-white/10 hover:bg-white/40 dark:hover:bg-white/5">
              <th scope="row" className="px-1.5 py-3 sm:px-6 sm:py-4 text-xs sm:text-sm font-medium text-slate-900 sm:whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3  rounded-full mr-2 shrink-0 hidden sm:block"></span>
                Population Density
                <span className="hidden sm:inline text-xs text-slate-500 ml-1" title="People per square kilometer">/km²</span>
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-1.5 py-3 sm:px-6 sm:py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.population_density.toLocaleString()}</span>
                    <span className={`text-[10px] sm:text-xs px-2 py-0.5 rounded-xl sm:rounded-full mt-1 ${pointsBadge(city.score_breakdown.density_score, 10).className}`}>
                      {city.score_breakdown.density_score}/10<span className="hidden sm:inline"> pts</span> · {pointsBadge(city.score_breakdown.density_score, 10).label}
                    </span>
                  </div>
                </td>
              ))}
            </tr>
            <tr className="border-b border-white/40 dark:border-white/10 hover:bg-white/40 dark:hover:bg-white/5">
              <th scope="row" className="px-1.5 py-3 sm:px-6 sm:py-4 text-xs sm:text-sm font-medium text-slate-900 sm:whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3  rounded-full mr-2 shrink-0 hidden sm:block"></span>
                Literacy Rate
                <span className="hidden sm:inline text-xs text-slate-500 ml-1">(of population)</span>
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-1.5 py-3 sm:px-6 sm:py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.literacy_rate}%</span>
                    <span className={`text-[10px] sm:text-xs px-2 py-0.5 rounded-xl sm:rounded-full mt-1 ${pointsBadge(city.score_breakdown.literacy_score, 20).className}`}>
                      {city.score_breakdown.literacy_score}/20<span className="hidden sm:inline"> pts</span> · {pointsBadge(city.score_breakdown.literacy_score, 20).label}
                    </span>
                  </div>
                </td>
              ))}
            </tr>
            <tr className="border-b border-white/40 dark:border-white/10 hover:bg-white/40 dark:hover:bg-white/5">
              <th scope="row" className="px-1.5 py-3 sm:px-6 sm:py-4 text-xs sm:text-sm font-medium text-slate-900 sm:whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3  rounded-full mr-2 shrink-0 hidden sm:block"></span>
                Crime Rate
                <span className="hidden sm:inline text-xs text-slate-500 ml-1" title="Crimes registered per 100,000 population">(per 100k people)</span>
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-1.5 py-3 sm:px-6 sm:py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.crime_rate}</span>
                    <span className={`text-[10px] sm:text-xs px-2 py-0.5 rounded-xl sm:rounded-full mt-1 ${pointsBadge(city.score_breakdown.crime_score, 25).className}`}>
                      {city.score_breakdown.crime_score}/25<span className="hidden sm:inline"> pts</span> · {pointsBadge(city.score_breakdown.crime_score, 25).label}
                    </span>
                  </div>
                </td>
              ))}
            </tr>
          </tbody>
          <tfoot>
            <tr className="bg-emerald-50/50 dark:bg-emerald-900/20">
              <th scope="row" className="px-1.5 py-4 sm:px-6 sm:py-6 font-bold text-xs sm:text-lg text-slate-900 sm:whitespace-nowrap dark:text-white">
                FINAL LIVABILITY SCORE
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-1.5 py-4 sm:px-6 sm:py-6 text-center">
                  <div className="flex flex-col items-center gap-1">
                    <div className={`text-2xl sm:text-3xl font-bold px-3 sm:px-4 py-2 rounded-xl ${getScoreBand(city.metrics.livability_score).badge}`}>
                      {city.metrics.livability_score}
                    </div>
                    <span className="text-xs font-semibold text-slate-600 dark:text-slate-300">
                      {getScoreBand(city.metrics.livability_score).label}
                    </span>
                  </div>
                </td>
              ))}
            </tr>
          </tfoot>
        </table>
      </div>
    </div>
  );
};

export default ComparisonTable;
