import React from 'react';
import { ChatMessage as ChatMessageType, CityDetail } from '../../types';
import ChatComparison from './ChatComparison';
import ChatCityCard from './ChatCityCard';
import FormattedText from './FormattedText';

interface ChatMessageProps {
  message: ChatMessageType;
  onFollowUpClick: (question: string) => void;
}

const ChatMessage: React.FC<ChatMessageProps> = ({ message, onFollowUpClick }) => {
  const isUser = message.role === 'user';
  // A comparison answer carries the full city data, so it gets the same table and chart as the Compare page.
  const compared = message.data?.comparison;
  const comparedCities = Array.isArray(compared) && compared.length >= 2 ? (compared as CityDetail[]) : null;
  // A city answer carries that city's full data, so it gets a compact version of the city page.
  const city = message.data?.city as CityDetail | undefined;
  const cityCard = city && city.metrics && city.score_breakdown ? city : null;

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="font-sans font-light whitespace-pre-wrap break-words bg-gradient-to-r from-emerald-500 to-teal-600 text-white px-6 py-3 rounded-2xl rounded-tr-sm max-w-[80%] shadow-md">
          {message.content}
        </div>
      </div>
    );
  }

  return (
    <div className="flex justify-start">
      <div className="glass-card p-6 rounded-2xl rounded-tl-sm max-w-[85%] w-full">
        <div className="flex items-center gap-3 mb-4 border-b border-slate-100 dark:border-slate-700/50 pb-3">
          <div className="bg-emerald-100 dark:bg-emerald-900/50 p-2 rounded-lg text-emerald-700 dark:text-emerald-400">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path></svg>
          </div>
          <span className="font-semibold text-slate-800 dark:text-slate-200">HabitatIQ</span>
        </div>
        
        <div className="text-slate-700 dark:text-slate-300 whitespace-pre-wrap leading-relaxed">
          <FormattedText text={message.content} />
        </div>

        {comparedCities && (
          <div className="mt-6">
            <ChatComparison cities={comparedCities} />
          </div>
        )}

        {cityCard && (
          <div className="mt-6">
            <ChatCityCard city={cityCard} />
          </div>
        )}

        {message.recommendations && message.recommendations.length > 0 && (
          <div className="mt-6 space-y-3">
            <h4 className="text-sm font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">Recommendations</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 overflow-x-hidden">
              {message.recommendations.map((rec, idx) => (
                <div key={idx} className="glass-subtle p-4 rounded-xl hover:shadow-md transition-shadow overflow-hidden">
                  {/* The badge drops below a long name (Thiruvananthapuram) instead of cutting it off. */}
                  <div className="flex flex-wrap justify-between items-start mb-2 gap-2">
                    <span className={`min-w-0 font-bold text-slate-900 dark:text-white [overflow-wrap:anywhere] ${rec.city.length > 12 ? 'text-base' : 'text-lg'}`}>{rec.city}</span>
                    <span className="bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400 text-xs px-2 py-1 rounded-full font-bold shrink-0">
                      {rec.metric ? `${rec.score}` : `${rec.score}/100`}
                      {rec.metric && <span className="text-[10px] ml-1 opacity-75">{rec.metric}</span>}
                    </span>
                  </div>
                  <p className="text-sm text-slate-600 dark:text-slate-400 mb-3 line-clamp-2">{rec.reason}</p>
                  
                  <div className="space-y-2 text-xs">
                    <div className="flex items-start gap-2">
                      <span className="w-3 shrink-0 text-center text-green-600 dark:text-green-400 font-semibold" aria-hidden="true">+</span>
                      <span className="min-w-0 text-slate-600 dark:text-slate-400"><span className="sr-only">Strengths: </span>{rec.strengths.slice(0, 2).join(', ') || 'Solid overall'}</span>
                    </div>
                    {rec.weaknesses.length > 0 && (
                      <div className="flex items-start gap-2">
                        <span className="w-3 shrink-0 text-center text-red-500 dark:text-red-400 font-semibold" aria-hidden="true">&minus;</span>
                        <span className="min-w-0 text-slate-600 dark:text-slate-400"><span className="sr-only">Weaknesses: </span>{rec.weaknesses.slice(0, 2).join(', ')}</span>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {message.follow_up_questions && message.follow_up_questions.length > 0 && (
          <div className="mt-6 pt-4 border-t border-slate-100 dark:border-slate-700/50">
            <div className="flex flex-wrap gap-2">
              {message.follow_up_questions.map((q, idx) => (
                <button
                  key={idx}
                  onClick={() => onFollowUpClick(q)}
                  className="text-xs px-3 py-1.5 bg-emerald-50 dark:bg-emerald-900/20 text-emerald-700 dark:text-emerald-400 rounded-full hover:bg-emerald-100 dark:hover:bg-emerald-900/40 transition-colors border border-emerald-100 dark:border-emerald-800"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ChatMessage;
