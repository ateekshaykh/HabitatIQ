import React from 'react';
import { getScoreBand } from '../../utils/scoreBand';

interface ProgressBarProps {
  progress: number;
  label?: string;
}

const ProgressBar: React.FC<ProgressBarProps> = ({ progress, label }) => {
  const band = getScoreBand(progress);

  return (
    <div className="w-full">
      {label && (
        <div className="flex justify-between mb-1">
          <span className="text-xs font-medium text-slate-700 dark:text-slate-300">{label}</span>
          <span className="text-xs font-medium text-slate-700 dark:text-slate-300">{progress}%</span>
        </div>
      )}
      <div
        className="w-full bg-white/40 rounded-full h-2.5 dark:bg-white/10"
        role="progressbar"
        aria-label={label ?? 'Score'}
        aria-valuenow={progress}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuetext={`${progress} out of 100, ${band.label}`}
      >
        <div className={`h-2.5 rounded-full ${band.bar} transition-all duration-1000 ease-out`} style={{ width: `${progress}%` }}></div>
      </div>
    </div>
  );
};

export default ProgressBar;
