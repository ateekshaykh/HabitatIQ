import React from 'react';
import { getScoreBand } from '../../utils/scoreBand';

interface ScoreCardProps {
  score: number;
  label: string;
}

const ScoreCard: React.FC<ScoreCardProps> = ({ score, label }) => {
  const band = getScoreBand(score);

  return (
    <div className="glass-card p-4 flex flex-col items-center justify-center text-center overflow-hidden">
      <div className={`text-4xl font-bold ${band.text}`}>
        {score}
      </div>
      <div className="text-xs font-semibold text-slate-600 dark:text-slate-300">{band.label}</div>
      <div className="text-sm text-slate-500 dark:text-slate-400 mt-1 uppercase tracking-wider font-semibold truncate" title={label}>
        {label}
      </div>
    </div>
  );
};

export default ScoreCard;
