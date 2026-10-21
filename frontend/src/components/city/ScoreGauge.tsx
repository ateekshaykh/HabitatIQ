import React, { useEffect, useState } from 'react';
import { getScoreBand } from '../../utils/scoreBand';

interface ScoreGaugeProps {
  score: number;
  size?: number;
}

const ScoreGauge: React.FC<ScoreGaugeProps> = ({ score, size = 200 }) => {
  const [currentScore, setCurrentScore] = useState(0);

  useEffect(() => {
    const duration = 1500;
    const steps = 60;
    const stepTime = duration / steps;
    let currentStep = 0;

    const timer = setInterval(() => {
      currentStep++;
      setCurrentScore(Math.min(Math.round((score / steps) * currentStep), score));
      
      if (currentStep >= steps) {
        clearInterval(timer);
      }
    }, stepTime);

    return () => clearInterval(timer);
  }, [score]);

  const band = getScoreBand(score);
  const animatedBand = getScoreBand(currentScore);

  const strokeWidth = size * 0.08;
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const strokeDashoffset = circumference - (currentScore / 100) * circumference;

  return (
    <div
      className="relative flex items-center justify-center"
      style={{ width: size, height: size }}
      role="img"
      aria-label={`Livability score ${score} out of 100: ${band.label}`}
    >
      <svg className="transform -rotate-90 w-full h-full" aria-hidden="true">
        {/* Background Circle */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="currentColor"
          strokeWidth={strokeWidth}
          fill="transparent"
          className="text-slate-200 dark:text-slate-700"
        />
        {/* Progress Circle */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="currentColor"
          strokeWidth={strokeWidth}
          fill="transparent"
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
          className={`transition-all duration-300 ease-out ${animatedBand.text}`}
          strokeLinecap="round"
        />
      </svg>
      <div className="absolute flex flex-col items-center justify-center text-center" aria-hidden="true">
        {/* Text scales with the ring, so a small gauge never spills over its edge. Matches text-5xl / text-xs at 220px. */}
        <span className={`font-bold leading-none ${animatedBand.text}`} style={{ fontSize: Math.round(size * 0.218) }}>
          {currentScore}
        </span>
        <span className="uppercase tracking-widest font-semibold text-slate-500 dark:text-slate-400 mt-1" style={{ fontSize: Math.max(10, Math.round(size * 0.055)) }}>
          Livability
        </span>
        <span className={`mt-2 px-3 py-0.5 rounded-full font-bold ${band.badge}`} style={{ fontSize: Math.max(10, Math.round(size * 0.055)) }}>{band.label}</span>
      </div>
    </div>
  );
};

export default ScoreGauge;
