import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import ComparisonResults from '../compare/ComparisonResults';
import CityDetailView from '../city/CityDetailView';
import ChatMessageItem from '../chat/ChatMessage';
import ChatInput from '../chat/ChatInput';
import { previewChat, previewCities, previewSummary } from '../../data/previewSample';

type TabId = 'compare' | 'city' | 'chat';

const tabs: { id: TabId; label: string; path: string; description: string }[] = [
  {
    id: 'compare',
    label: 'Compare cities',
    path: '/compare',
    description: 'The Compare page showing Chennai, Delhi and Mumbai side by side with a score table, chart and AI insights.',
  },
  {
    id: 'city',
    label: 'City details',
    path: '/city/Chennai',
    description: 'The city page for Chennai with its livability gauge, metric cards, score breakdown and AI analysis.',
  },
  {
    id: 'chat',
    label: 'Ask AI',
    path: '/chat',
    description: 'The Ask AI chat answering which city has the cleanest air, with recommendation cards and follow-up questions.',
  },
];

const sampleCities = ['Chennai', 'Delhi', 'Mumbai'];

/** The Compare page's header and city picker, shown as it looks once three cities are chosen. */
const CompareHeader = () => (
  <div className="max-w-screen-xl mx-auto p-4 md:p-6 lg:p-8 pb-0 md:pb-0 lg:pb-0">
    <div className="mb-8">
      <h2 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">Compare Locations</h2>
      <p className="text-slate-600 dark:text-slate-400">Select 2 to 3 cities to compare their livability scores side-by-side.</p>
    </div>
    <div className="glass-card p-6 mb-8 flex flex-col md:flex-row gap-4 items-end">
      <div className="flex-grow w-full">
        <p className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">Select Cities (Min: 2, Max: 3)</p>
        <div className="flex flex-wrap gap-2 mb-3">
          {sampleCities.map((city) => (
            <span key={city} className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-emerald-100 text-emerald-900 dark:bg-emerald-900/50 dark:text-emerald-300">
              {city}
              <span className="ml-2 text-emerald-400">&times;</span>
            </span>
          ))}
        </div>
        <div className="relative">
          <input
            type="text"
            className="w-full p-4 pl-10 text-sm text-slate-900 glass-input rounded-xl dark:text-white disabled:opacity-50"
            placeholder="Maximum 3 cities selected"
            disabled
            tabIndex={-1}
          />
          <div className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none">
            <svg className="w-4 h-4 text-slate-500 dark:text-slate-400" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 20 20">
              <path stroke="currentColor" strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="m19 19-4-4m0-7A7 7 0 1 1 1 8a7 7 0 0 1 14 0Z" />
            </svg>
          </div>
        </div>
      </div>
      <div className="btn-primary w-full md:w-auto h-[54px] whitespace-nowrap text-center">Compare Selected</div>
    </div>
  </div>
);

const ChatScreen = () => (
  <div className="flex flex-col min-h-[520px]">
    <div className="flex-grow p-4 space-y-6">
      {previewChat.map((msg) => (
        <ChatMessageItem key={msg.id} message={msg} onFollowUpClick={() => undefined} />
      ))}
    </div>
    <ChatInput onSendMessage={() => undefined} loading={false} />
  </div>
);

/**
 * A tabbed look at the real Compare, City and Chat screens. It renders the app's own components with data
 * captured from the real API, so it cannot drift from the product. The screens are inert: it is a preview.
 */
const ProductPreview = () => {
  const [active, setActive] = useState<TabId>('compare');
  const screenRef = useRef<HTMLDivElement>(null);

  // The screens are a preview, so keep visitors out of their links and fields. This is not the `inert` attribute,
  // because inert also blocks touch scrolling and the table cards must still scroll sideways on a phone.
  useEffect(() => {
    screenRef.current?.querySelectorAll('a, button, input').forEach((el) => el.setAttribute('tabindex', '-1'));
  }, [active]);
  const tab = tabs.find((t) => t.id === active) ?? tabs[0];

  return (
    <div>
      <div role="tablist" aria-label="App screens" className="flex flex-wrap justify-center gap-2 mb-6">
        {tabs.map((t) => (
          <button
            key={t.id}
            id={`preview-tab-${t.id}`}
            role="tab"
            type="button"
            aria-selected={active === t.id}
            aria-controls="preview-panel"
            onClick={() => setActive(t.id)}
            className={`px-4 py-2 rounded-full text-sm font-semibold transition-colors ${
              active === t.id
                ? 'bg-gradient-to-r from-emerald-500 to-teal-600 text-white shadow-md'
                : 'glass text-slate-700 dark:text-slate-200 hover:text-emerald-700 dark:hover:text-emerald-400'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div className="glass-card overflow-hidden">
        <div className="flex items-center gap-2 px-4 py-3 border-b border-white/40 dark:border-white/10" aria-hidden="true">
          <span className="w-3 h-3 rounded-full bg-red-400/80" />
          <span className="w-3 h-3 rounded-full bg-yellow-400/80" />
          <span className="w-3 h-3 rounded-full bg-green-400/80" />
          <span className="ml-3 px-3 py-0.5 rounded-md bg-white/50 dark:bg-white/10 text-xs font-medium text-slate-500 dark:text-slate-400">
            {tab.path}
          </span>
        </div>

        <div id="preview-panel" role="tabpanel" aria-labelledby={`preview-tab-${active}`}>
          <p className="sr-only">{tab.description}</p>
          {/* The screens use the app's own responsive layouts, so on a phone visitors see what a phone user gets.
              Links and fields are switched off (no clicks, no tab stops), but the table cards can still be swiped. */}
          <div className="overflow-x-hidden">
            <div
              ref={screenRef}
              aria-hidden="true"
              className="select-none [&_a]:pointer-events-none [&_button]:pointer-events-none [&_input]:pointer-events-none"
              onClickCapture={(e) => {
                if ((e.target as HTMLElement).closest('a')) e.preventDefault();
              }}
            >
              {active === 'compare' && (
                <div className="pb-8">
                  <CompareHeader />
                  <div className="max-w-screen-xl mx-auto px-4 md:px-6 lg:px-8">
                    <ComparisonResults data={{ cities: previewCities, ai_summary: previewSummary }} />
                  </div>
                </div>
              )}
              {active === 'city' && <CityDetailView city={previewCities[0]} />}
              {active === 'chat' && <ChatScreen />}
            </div>
          </div>
        </div>
      </div>

      <p className="mt-4 text-center text-sm text-slate-500 dark:text-slate-400">
        <span className="sm:hidden">Swipe the tables sideways to see more. </span>
        Real screens from the app, shown with sample results.{' '}
        <Link to="/compare" className="font-medium text-emerald-700 dark:text-emerald-400 hover:underline">
          Try it with your own shortlist &rarr;
        </Link>
      </p>
    </div>
  );
};

export default ProductPreview;
