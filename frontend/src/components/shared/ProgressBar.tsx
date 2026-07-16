import React from 'react';

interface ProgressBarProps {
  progress: number;
  label?: string;
}

const ProgressBar: React.FC<ProgressBarProps> = ({ progress, label }) => {
  const getColorClass = (val: number) => {
    if (val >= 80) return 'bg-green-500';
    if (val >= 60) return 'bg-emerald-400';
    if (val >= 40) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  return (
    <div className="w-full">
      {label && (
        <div className="flex justify-between mb-1">
          <span className="text-xs font-medium text-slate-700 dark:text-slate-300">{label}</span>
          <span className="text-xs font-medium text-slate-700 dark:text-slate-300">{progress}%</span>
        </div>
      )}
      <div className="w-full bg-slate-200 rounded-full h-2.5 dark:bg-slate-700">
        <div className={`h-2.5 rounded-full ${getColorClass(progress)} transition-all duration-1000 ease-out`} style={{ width: `${progress}%` }}></div>
      </div>
    </div>
  );
};

export default ProgressBar;
