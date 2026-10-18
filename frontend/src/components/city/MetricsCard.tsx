import React from 'react';
import ProgressBar from '../shared/ProgressBar';

interface MetricsCardProps {
  label: string;
  value: string | number;
  unit?: string;
  score: number;
}

const MetricsCard: React.FC<MetricsCardProps> = ({ label, value, unit, score }) => {
  return (
    <div className="glass-card p-6 flex flex-col hover:shadow-xl transition-shadow duration-300 overflow-hidden">
      <div className="flex justify-between items-start mb-4 gap-2">
        <h3 className="text-lg font-semibold text-slate-800 dark:text-slate-200 truncate" title={label}>{label}</h3>
        <div className="bg-emerald-100 dark:bg-emerald-900/50 text-emerald-900 dark:text-emerald-300 text-xs font-bold px-2 py-1 rounded-full shrink-0">
          Score: {score}/100
        </div>
      </div>
      <div className="mb-6 flex items-baseline">
        <span className="text-3xl font-bold text-slate-900 dark:text-white">{value}</span>
        {unit && <span className="ml-2 text-sm text-slate-500 dark:text-slate-400">{unit}</span>}
      </div>
      <div className="mt-auto">
        <ProgressBar progress={score} />
      </div>
    </div>
  );
};

export default MetricsCard;
