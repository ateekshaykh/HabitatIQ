import React from 'react';

interface SuggestedQuestionsProps {
  onSelect: (question: string) => void;
}

const SuggestedQuestions: React.FC<SuggestedQuestionsProps> = ({ onSelect }) => {
  const suggestions = [
    "Suggest a city for my family",
    "Which city has the cleanest air?",
    "Compare Pune and Bengaluru",
    "Best city for education?",
    "Recommend cities with low crime",
    "Which city has the best weather?"
  ];

  return (
    <div className="flex flex-col items-center justify-center min-h-full p-6 sm:p-8 text-center animate-fade-in-up">
      <div className="bg-emerald-100 dark:bg-emerald-900/30 p-4 rounded-full mb-6">
        <svg className="w-12 h-12 text-emerald-700 dark:text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"></path>
        </svg>
      </div>
      <h2 className="text-2xl font-bold text-slate-800 dark:text-white mb-2">Welcome to HabitatIQ</h2>
      <p className="text-slate-500 dark:text-slate-400 mb-8 max-w-md">
        I can help you analyze Indian cities based on air quality, safety, climate, and more. Try asking one of these questions:
      </p>
      
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-3xl w-full">
        {suggestions.map((q, idx) => (
          <button
            key={idx}
            onClick={() => onSelect(q)}
            className="glass-card px-4 py-3 text-sm text-left text-slate-700 dark:text-slate-300 hover:text-emerald-700 dark:hover:text-emerald-400 hover:border-emerald-300 dark:hover:border-emerald-700 transition-colors"
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  );
};

export default SuggestedQuestions;
