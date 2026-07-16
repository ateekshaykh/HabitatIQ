import React from 'react';

interface ScoreCardProps {
  score: number;
  label: string;
}

const ScoreCard: React.FC<ScoreCardProps> = ({ score, label }) => {
  const getColorClass = (val: number) => {
    if (val >= 80) return 'text-green-500';
    if (val >= 60) return 'text-emerald-400';
    if (val >= 40) return 'text-yellow-500';
    return 'text-red-500';
  };

  return (
    <div className="glass-card p-4 flex flex-col items-center justify-center text-center overflow-hidden">
      <div className={`text-4xl font-bold ${getColorClass(score)}`}>
        {score}
      </div>
      <div className="text-sm text-slate-500 dark:text-slate-400 mt-1 uppercase tracking-wider font-semibold truncate" title={label}>
        {label}
      </div>
    </div>
  );
};

export default ScoreCard;
