import React, { useState, useEffect } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  type ChartOptions,
} from 'chart.js';
import { Bar as BarChart } from 'react-chartjs-2';
import { CityDetail } from '../../types';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
);

interface ComparisonChartProps {
  cities: CityDetail[];
}

const ComparisonChart: React.FC<ComparisonChartProps> = ({ cities }) => {
  const [isDark, setIsDark] = useState(() => document.documentElement.classList.contains('dark'));

  useEffect(() => {
    const observer = new MutationObserver(() => {
      setIsDark(document.documentElement.classList.contains('dark'));
    });
    
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['class'],
    });

    return () => observer.disconnect();
  }, []);

  const textColor = isDark ? '#cbd5e1' : '#1e293b';
  const gridColor = isDark ? '#334155' : '#cbd5e1';

  const options: ChartOptions<'bar'> = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top' as const,
        labels: {
          color: textColor,
          font: { family: "'Outfit', sans-serif", size: 13, weight: 500 }
        },
      },
      title: {
        display: false,
      },
      tooltip: {
        backgroundColor: isDark ? 'rgba(30, 41, 59, 0.95)' : 'rgba(255, 255, 255, 0.95)',
        titleColor: isDark ? '#fff' : '#0f172a',
        bodyColor: isDark ? '#cbd5e1' : '#334155',
        borderColor: isDark ? '#475569' : '#e2e8f0',
        borderWidth: 1,
        padding: 12,
        boxPadding: 6,
        usePointStyle: true,
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        max: 100,
        grid: { color: gridColor },
        ticks: { color: textColor, font: { family: "'Outfit', sans-serif" } }
      },
      x: {
        grid: { display: false },
        ticks: { color: textColor, font: { family: "'Outfit', sans-serif" } }
      },
    },
  };

  // Max points per parameter, matching the scoring weights, used for the text alternative.
  const chartRows = [
    { label: 'Air quality', max: 30 },
    { label: 'Safety', max: 25 },
    { label: 'Education', max: 20 },
    { label: 'Climate', max: 15 },
    { label: 'Crowding', max: 10 },
  ];
  const labels = ['AQI Score', 'Crime Score', 'Literacy Score', 'Temp Score', 'Density Score'];

  // Brand green first, then blue and amber so the three cities stay easy to tell apart.
  const colors = isDark ? [
    { bg: 'rgba(16, 185, 129, 0.8)', border: 'rgb(16, 185, 129)' }, // Emerald
    { bg: 'rgba(59, 130, 246, 0.8)', border: 'rgb(59, 130, 246)' }, // Blue
    { bg: 'rgba(245, 158, 11, 0.8)', border: 'rgb(245, 158, 11)' }, // Amber
  ] : [
    { bg: 'rgba(5, 150, 105, 0.9)', border: 'rgb(5, 150, 105)' }, // Emerald darker for light
    { bg: 'rgba(37, 99, 235, 0.9)', border: 'rgb(37, 99, 235)' }, // Blue darker
    { bg: 'rgba(217, 119, 6, 0.9)', border: 'rgb(217, 119, 6)' }, // Amber darker
  ];

  const data = {
    labels,
    datasets: cities.map((city, index) => ({
      label: city.name,
      data: [
        city.score_breakdown.aqi_score,
        city.score_breakdown.crime_score,
        city.score_breakdown.literacy_score,
        city.score_breakdown.temperature_score,
        city.score_breakdown.density_score,
      ],
      backgroundColor: colors[index % colors.length].bg,
      borderColor: colors[index % colors.length].border,
      borderWidth: 1,
      borderRadius: 4,
    })),
  };

  const summary = `Bar chart comparing ${cities.map((c) => c.name).join(', ')} on five parameter scores. A table with the same values follows.`;

  return (
    <div className="glass-card p-6 h-[400px]">
      <h3 className="text-lg font-semibold mb-4 text-slate-800 dark:text-slate-200">Parameter Scores Comparison</h3>
      <div className="h-[300px]">
        <BarChart options={options} data={data} role="img" aria-label={summary} />
      </div>
      {/* The same data as text, for screen readers */}
      <table className="sr-only">
        <caption>Parameter scores by city</caption>
        <thead>
          <tr>
            <th scope="col">Parameter</th>
            {cities.map((city) => (
              <th key={city.name} scope="col">{city.name}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {chartRows.map((row, i) => (
            <tr key={row.label}>
              <th scope="row">{row.label} (out of {row.max})</th>
              {cities.map((city) => (
                <td key={city.name}>{data.datasets[cities.indexOf(city)].data[i]}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default ComparisonChart;
