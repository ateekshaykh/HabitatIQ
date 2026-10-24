import React from 'react';
import ProgressBar from '../shared/ProgressBar';
import { getScoreBand } from '../../utils/scoreBand';
import { crimeBasisNote, formatCrimeRate } from '../../utils/crime';
import type { LivabilityMetrics } from '../../types';

interface CrimeCardProps {
  metrics: LivabilityMetrics;
  /** The crime score as a percentage. */
  score: number;
}

/** Safety card: the two NCRB figures behind the crime score, side by side, with a note when they are approximate. */
const CrimeCard: React.FC<CrimeCardProps> = ({ metrics, score }) => {
  const band = getScoreBand(score);
  const note = crimeBasisNote(metrics.crime_basis);

  return (
    <div className="glass-card p-6 flex flex-col hover:shadow-xl transition-shadow duration-300 overflow-hidden">
      <div className="flex flex-wrap justify-between items-start mb-4 gap-2">
        <h3 className="text-lg font-semibold text-slate-800 dark:text-slate-200">Safety (crime)</h3>
        <div className={`${band.badge} text-xs font-bold px-2 py-1 rounded-full shrink-0 whitespace-nowrap`}>
          {score}/100 · {band.label}
        </div>
      </div>
      <div className="mb-4 grid grid-cols-2 gap-4">
        <div title="Cases registered under IPC/BNS per 100,000 people, everyday and serious crime together (NCRB 2024)">
          <div className="text-3xl font-bold text-slate-900 dark:text-white">{formatCrimeRate(metrics.crime_rate)}</div>
          <div className="text-xs text-slate-500 dark:text-slate-400">reported crime per 100k</div>
        </div>
        {metrics.violent_crime_rate != null && (
          <div title="Murder, rape, kidnapping, robbery, riots, arson and similar, per 100,000 people. Simple hurt is left out (NCRB 2024)">
            <div className="text-3xl font-bold text-slate-900 dark:text-white">{formatCrimeRate(metrics.violent_crime_rate)}</div>
            <div className="text-xs text-slate-500 dark:text-slate-400">serious violent crime per 100k</div>
          </div>
        )}
      </div>
      {note && (
        <p className="text-xs text-amber-700 dark:text-amber-400 mb-3" title={note.detail}>
          <span className="font-semibold">{note.label}.</span> {note.detail}
        </p>
      )}
      <div className="mt-auto">
        <ProgressBar progress={score} label={undefined} />
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-2">Source: NCRB, Crime in India 2024. Half the score for each figure.</p>
      </div>
    </div>
  );
};

export default CrimeCard;
