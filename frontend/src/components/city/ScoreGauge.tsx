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
        <span className={`text-5xl font-bold ${animatedBand.text}`}>
          {currentScore}
        </span>
        <span className="text-xs uppercase tracking-widest font-semibold text-slate-500 dark:text-slate-400 mt-1">
          Livability
        </span>
        <span className={`mt-2 px-3 py-0.5 rounded-full text-xs font-bold ${band.badge}`}>{band.label}</span>
      </div>
    </div>
  );
};

export default ScoreGauge;
