import React from 'react';
import { Link } from 'react-router-dom';
import { CityDetail } from '../../types';

interface ComparisonTableProps {
  cities: CityDetail[];
}

const ComparisonTable: React.FC<ComparisonTableProps> = ({ cities }) => {
  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600 dark:text-green-400 bg-green-100 dark:bg-green-900/30';
    if (score >= 60) return 'text-emerald-600 dark:text-emerald-400 bg-emerald-100 dark:bg-emerald-900/30';
    if (score >= 40) return 'text-yellow-600 dark:text-yellow-400 bg-yellow-100 dark:bg-yellow-900/30';
    return 'text-red-600 dark:text-red-400 bg-red-100 dark:bg-red-900/30';
  };

  return (
    <div className="glass-card overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left text-slate-500 dark:text-slate-400">
          <thead className="text-xs text-slate-700 uppercase bg-slate-50/80 dark:bg-slate-800/80 dark:text-slate-300">
            <tr>
              <th scope="col" className="px-6 py-4">Parameter</th>
              {cities.map(city => (
                <th key={city.id} scope="col" className="px-6 py-4 text-center text-lg">
                  <Link to={`/city/${city.name}`} className="hover:text-indigo-600 dark:hover:text-indigo-400 transition-colors">
                    {city.name}
                  </Link>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr className="bg-white dark:bg-slate-800 border-b dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700/50">
              <th scope="row" className="px-6 py-4 font-medium text-slate-900 whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3 bg-blue-500 rounded-full mr-2"></span>
                Air Quality (AQI)
                <span className="text-xs text-slate-500 ml-1" title="Lower is better. 0-50 = Good, 51-100 = Moderate, 101-150 = Unhealthy for sensitive groups">(lower is better)</span>
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-6 py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.aqi}</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full mt-1 ${getScoreColor(city.score_breakdown.aqi_score)}`}>
                      {city.score_breakdown.aqi_score}/30 pts
                    </span>
                  </div>
                </td>
              ))}
            </tr>
            <tr className="bg-white dark:bg-slate-800 border-b dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700/50">
              <th scope="row" className="px-6 py-4 font-medium text-slate-900 whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3 bg-orange-500 rounded-full mr-2"></span>
                Temperature
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-6 py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.avg_temperature}°C</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full mt-1 ${getScoreColor(city.score_breakdown.temperature_score)}`}>
                      {city.score_breakdown.temperature_score}/15 pts
                    </span>
                  </div>
                </td>
              ))}
            </tr>
            <tr className="bg-white dark:bg-slate-800 border-b dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700/50">
              <th scope="row" className="px-6 py-4 font-medium text-slate-900 whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3 bg-purple-500 rounded-full mr-2"></span>
                Population Density
                <span className="text-xs text-slate-500 ml-1" title="People per square kilometer">/km²</span>
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-6 py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.population_density.toLocaleString()}</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full mt-1 ${getScoreColor(city.score_breakdown.density_score)}`}>
                      {city.score_breakdown.density_score}/10 pts
                    </span>
                  </div>
                </td>
              ))}
            </tr>
            <tr className="bg-white dark:bg-slate-800 border-b dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700/50">
              <th scope="row" className="px-6 py-4 font-medium text-slate-900 whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3 bg-green-500 rounded-full mr-2"></span>
                Literacy Rate
                <span className="text-xs text-slate-500 ml-1">(of population)</span>
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-6 py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.literacy_rate}%</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full mt-1 ${getScoreColor(city.score_breakdown.literacy_score)}`}>
                      {city.score_breakdown.literacy_score}/20 pts
                    </span>
                  </div>
                </td>
              ))}
            </tr>
            <tr className="bg-white dark:bg-slate-800 border-b dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700/50">
              <th scope="row" className="px-6 py-4 font-medium text-slate-900 whitespace-nowrap dark:text-white flex items-center">
                <span className="w-3 h-3 bg-red-500 rounded-full mr-2"></span>
                Crime Rate
                <span className="text-xs text-slate-500 ml-1" title="Crimes registered per 100,000 population">(per 100k people)</span>
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-6 py-4 text-center">
                  <div className="flex flex-col items-center">
                    <span className="text-lg font-semibold text-slate-800 dark:text-slate-200">{city.metrics.crime_rate}</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full mt-1 ${getScoreColor(city.score_breakdown.crime_score)}`}>
                      {city.score_breakdown.crime_score}/25 pts
                    </span>
                  </div>
                </td>
              ))}
            </tr>
          </tbody>
          <tfoot>
            <tr className="bg-indigo-50/50 dark:bg-indigo-900/20">
              <th scope="row" className="px-6 py-6 font-bold text-lg text-slate-900 whitespace-nowrap dark:text-white">
                FINAL LIVABILITY SCORE
              </th>
              {cities.map(city => (
                <td key={city.id} className="px-6 py-6 text-center">
                  <div className="flex justify-center">
                    <div className={`text-3xl font-bold px-4 py-2 rounded-xl ${getScoreColor(city.metrics.livability_score)}`}>
                      {city.metrics.livability_score}
                    </div>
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
