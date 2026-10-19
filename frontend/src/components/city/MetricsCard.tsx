import React from 'react';
import ProgressBar from '../shared/ProgressBar';
import { getScoreBand } from '../../utils/scoreBand';

interface MetricsCardProps {
  label: string;
  value: string | number;
  unit?: string;
  score: number;
}

const MetricsCard: React.FC<MetricsCardProps> = ({ label, value, unit, score }) => {
  const band = getScoreBand(score);

  return (
    <div className="glass-card p-6 flex flex-col hover:shadow-xl transition-shadow duration-300 overflow-hidden">
      <div className="flex justify-between items-start mb-4 gap-2">
        <h3 className="text-lg font-semibold text-slate-800 dark:text-slate-200 truncate" title={label}>{label}</h3>
        <div className={`${band.badge} text-xs font-bold px-2 py-1 rounded-full shrink-0 whitespace-nowrap`}>
          {score}/100 · {band.label}
        </div>
      </div>
      <div className="mb-6 flex items-baseline">
        <span className="text-3xl font-bold text-slate-900 dark:text-white">{value}</span>
        {unit && <span className="ml-2 text-sm text-slate-500 dark:text-slate-400">{unit}</span>}
      </div>
      <div className="mt-auto">
        <ProgressBar progress={score} label={undefined} />
      </div>
    </div>
  );
};

export default MetricsCard;
