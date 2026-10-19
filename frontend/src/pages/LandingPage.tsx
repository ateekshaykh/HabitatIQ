import { Link } from 'react-router-dom';
import { preloadPage } from './lazyPages';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const parameters = [
  { name: 'Air Quality', weight: 30, desc: 'Live air quality index from Open-Meteo, scored so cleaner air ranks higher.' },
  { name: 'Safety', weight: 25, desc: 'Crime rates from official NCRB data, compared fairly across cities.' },
  { name: 'Education', weight: 20, desc: 'Literacy rates from Census data, a signal of schooling and opportunity.' },
  { name: 'Climate', weight: 15, desc: 'Average temperature and weather conditions from Open-Meteo.' },
  { name: 'Crowding', weight: 10, desc: 'Population density, showing how much room you get to breathe.' },
];

const steps = [
  { title: 'Ask in plain language', desc: 'Tell us what matters, such as a city for your family or the cleanest air.' },
  { title: 'AI analysis', desc: 'We score each city on live and official data across five parameters.' },
  { title: 'Get recommendations', desc: 'Receive a 0–100 livability score with a detailed breakdown per city.' },
  { title: 'Compare and decide', desc: 'Put cities side by side and read an AI summary to make the call.' },
];

const exampleQuestions = [
  'Suggest a city for my family',
  'Which city has the cleanest air?',
  'Best cities for retirees',
  'Compare Mumbai vs Bangalore',
];

// Sample figures shown in the product preview (same scoring rules as the live app)
const previewCities = [
  { name: 'Chennai', score: 82, scores: { aqi: 30, temp: 15, density: 2, literacy: 20, crime: 15 } },
  { name: 'Delhi', score: 48, scores: { aqi: 10, temp: 15, density: 4, literacy: 17, crime: 2 } },
  { name: 'Mumbai', score: 46, scores: { aqi: 0, temp: 12, density: 2, literacy: 17, crime: 15 } },
];

const previewRows = [
  { key: 'aqi', label: 'Air Quality', max: 30 },
  { key: 'crime', label: 'Safety', max: 25 },
  { key: 'literacy', label: 'Education', max: 20 },
  { key: 'temp', label: 'Climate', max: 15 },
  { key: 'density', label: 'Crowding', max: 10 },
] as const;

const scoreBadge = (score: number) =>
  score >= 80
    ? 'bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-400'
    : score >= 40
      ? 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-400'
      : 'bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-400';

const LandingPage = () => {
  useDocumentTitle();
  return (
    <div className="relative overflow-hidden">
      <div className="absolute top-0 -left-40 w-96 h-96 bg-emerald-500/30 rounded-full filter blur-3xl opacity-70" />
      <div className="absolute top-40 -right-40 w-96 h-96 bg-teal-500/30 rounded-full filter blur-3xl opacity-70" />

      {/* Hero */}
      <section className="relative z-10 text-center px-4 max-w-4xl mx-auto pt-16 pb-12 sm:pt-24 sm:pb-20">
        <span className="inline-block mb-6 px-4 py-1.5 rounded-full text-sm font-medium bg-emerald-100 text-emerald-800 dark:bg-emerald-900/50 dark:text-emerald-300">
          AI-powered city decision support
        </span>
        <h1 className="text-4xl sm:text-5xl md:text-7xl font-extrabold tracking-tight text-balance mb-6 text-slate-900 dark:text-white">
          Find the city that <span className="gradient-text">fits your life</span>
        </h1>
        <p className="text-lg sm:text-xl text-slate-600 dark:text-slate-300 mb-10 max-w-2xl mx-auto leading-relaxed">
          HabitatIQ scores and compares Indian cities on air quality, safety, education, climate and crowding, and
          gives personalised recommendations for your family's needs, so moving decisions rest on data instead of guesswork.
        </p>
        <div className="flex flex-col sm:flex-row gap-3 sm:gap-4 justify-center max-w-sm sm:max-w-none mx-auto">
          <Link to="/app" onMouseEnter={() => preloadPage('app')} onFocus={() => preloadPage('app')} className="btn-primary">Get Started</Link>
          <Link
            to="/compare"
            onMouseEnter={() => preloadPage('compare')}
            onFocus={() => preloadPage('compare')}
            className="px-6 py-3 rounded-xl font-semibold glass text-slate-800 dark:text-slate-100 hover:bg-white/80 dark:hover:bg-white/10 transition-colors"
          >
            Compare Cities
          </Link>
        </div>
      </section>

      {/* Product preview */}
      <section id="preview" className="relative z-10 px-4 max-w-4xl mx-auto pb-12 sm:pb-16">
        <div className="glass-card overflow-hidden">
          <div className="flex items-center gap-2 px-4 py-3 border-b border-white/40 dark:border-white/10">
            <span className="w-3 h-3 rounded-full bg-red-400/80" />
            <span className="w-3 h-3 rounded-full bg-yellow-400/80" />
            <span className="w-3 h-3 rounded-full bg-green-400/80" />
            <span className="ml-3 text-xs sm:text-sm font-medium text-slate-500 dark:text-slate-400">Compare Locations</span>
          </div>

          <div className="p-4 sm:p-8">
            <div className="grid grid-cols-[4.75rem_repeat(3,minmax(0,1fr))] sm:grid-cols-[8rem_repeat(3,minmax(0,1fr))] gap-x-3 sm:gap-x-6 gap-y-4 items-center">
              <div />
              {previewCities.map((c) => (
                <div key={c.name} className="text-center text-xs sm:text-sm font-bold uppercase tracking-wide text-slate-700 dark:text-slate-200">
                  {c.name}
                </div>
              ))}

              {previewRows.map((r) => (
                <div key={r.key} className="contents">
                  <div className="text-xs sm:text-sm font-medium text-slate-600 dark:text-slate-400">{r.label}</div>
                  {previewCities.map((c) => (
                    <div key={c.name}>
                      <div className="h-2 rounded-full bg-white/50 dark:bg-white/10">
                        <div
                          className="h-2 rounded-full bg-gradient-to-r from-emerald-500 to-teal-500"
                          style={{ width: `${(c.scores[r.key] / r.max) * 100}%` }}
                        />
                      </div>
                      <p className="mt-1 text-center text-[11px] sm:text-xs text-slate-500 dark:text-slate-400">
                        {c.scores[r.key]}/{r.max}
                      </p>
                    </div>
                  ))}
                </div>
              ))}

              <div className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white pt-2">Livability score</div>
              {previewCities.map((c) => (
                <div key={c.name} className="flex justify-center pt-2">
                  <span className={`px-3 py-1 rounded-lg text-lg sm:text-2xl font-bold ${scoreBadge(c.score)}`}>{c.score}</span>
                </div>
              ))}
            </div>

            <div className="mt-6 sm:mt-8 glass-subtle rounded-xl p-4 text-left">
              <p className="text-sm font-semibold gradient-text mb-1">AI Insights</p>
              <p className="text-sm text-slate-600 dark:text-slate-300">
                Chennai comes out on top with a livability score of 82, with notable strengths in air quality and
                education. Meanwhile, Delhi trails with a score of 48.
              </p>
            </div>
          </div>
        </div>
        <p className="mt-4 text-center text-sm text-slate-500 dark:text-slate-400">
          Sample comparison.{' '}
          <Link to="/compare" className="font-medium text-emerald-700 dark:text-emerald-400 hover:underline">
            Try it with your own shortlist &rarr;
          </Link>
        </p>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="relative z-10 px-4 max-w-5xl mx-auto py-12 sm:py-16">
        <h2 className="text-3xl font-bold text-center text-slate-900 dark:text-white mb-8 sm:mb-12">How it works</h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {steps.map((s, i) => (
            <div key={s.title} className="glass-card p-6 sm:p-8 flex sm:block gap-4">
              <div className="w-10 h-10 shrink-0 rounded-full bg-gradient-to-r from-emerald-500 to-teal-600 text-white font-bold flex items-center justify-center sm:mb-4">
                {i + 1}
              </div>
              <div>
                <h3 className="text-xl font-bold text-slate-900 dark:text-white mb-1 sm:mb-2">{s.title}</h3>
                <p className="text-slate-600 dark:text-slate-400">{s.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Example questions */}
      <section className="relative z-10 px-4 max-w-4xl mx-auto py-8 text-center">
        <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">Ask it anything</h2>
        <div className="flex flex-wrap justify-center gap-3">
          {exampleQuestions.map((q) => (
            <Link
              key={q}
              to="/chat"
              className="px-4 py-2.5 rounded-full text-sm font-medium glass text-slate-700 dark:text-slate-200 hover:text-emerald-700 dark:hover:text-emerald-400 hover:border-emerald-400/60 transition-colors"
            >
              &ldquo;{q}&rdquo;
            </Link>
          ))}
        </div>
      </section>

      {/* Parameters */}
      <section id="parameters" className="relative z-10 px-4 max-w-5xl mx-auto py-12 sm:py-16">
        <h2 className="text-3xl font-bold text-center text-slate-900 dark:text-white mb-4">
          Five parameters, one score
        </h2>
        <p className="text-center text-slate-600 dark:text-slate-400 mb-12 max-w-2xl mx-auto">
          Every city is scored out of 100, weighted by how much each factor shapes day-to-day living.
        </p>
        <div className="glass-card p-5 sm:p-8 space-y-6">
          {parameters.map((p) => (
            <div key={p.name}>
              <div className="flex justify-between mb-1">
                <span className="font-semibold text-slate-900 dark:text-white">{p.name}</span>
                <span className="text-sm font-medium text-emerald-700 dark:text-emerald-400">{p.weight}%</span>
              </div>
              <div className="h-2 rounded-full bg-white/50 dark:bg-white/10 mb-2">
                <div
                  className="h-2 rounded-full bg-gradient-to-r from-emerald-500 to-teal-500"
                  style={{ width: `${p.weight * (100 / 30)}%` }}
                />
              </div>
              <p className="text-sm text-slate-600 dark:text-slate-400">{p.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Technology */}
      <section id="data" className="relative z-10 px-4 max-w-3xl mx-auto py-12 sm:py-16 text-center">
        <h2 className="text-3xl font-bold text-slate-900 dark:text-white mb-4">Built on real data</h2>
        <p className="text-slate-600 dark:text-slate-400 leading-relaxed">
          HabitatIQ combines transparent rule-based scoring with AI-generated insights. Live weather and air quality
          come from Open-Meteo and are refreshed regularly, while crime and literacy figures come from official
          government sources, so every recommendation reflects the latest data available.
        </p>
      </section>

      {/* CTA */}
      <section className="relative z-10 text-center px-4 max-w-3xl mx-auto py-14 sm:py-20">
        <h2 className="text-3xl md:text-4xl font-bold text-slate-900 dark:text-white mb-4">
          Ready to explore?
        </h2>
        <p className="text-slate-600 dark:text-slate-400 mb-8">Jump in and compare your shortlist in under a minute.</p>
        <Link to="/app" className="btn-primary inline-block">Launch HabitatIQ</Link>
      </section>
    </div>
  );
};

export default LandingPage;
