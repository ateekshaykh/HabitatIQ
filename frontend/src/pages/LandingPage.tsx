import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { preloadPage } from './lazyPages';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const parameters = [
  { name: 'Air Quality', weight: 30, desc: 'Live air quality index from Open-Meteo, with the World Air Quality Index (WAQI) as a backup, scored so cleaner air ranks higher.' },
  { name: 'Safety', weight: 25, desc: 'Half reported crime and half serious violent crime, per 100,000 people, from NCRB Crime in India 2024 and compared with the NCRB metropolitan-city average. Fewer crimes scores higher. NCRB cautions that crime figures alone should not be used to rank cities.' },
  { name: 'Education', weight: 20, desc: 'Share of people aged 7 and over who can read and write, from the 2011 Census, a signal of schooling and opportunity. A higher share scores higher.' },
  { name: 'Climate', weight: 15, desc: 'Current temperature from Open-Meteo, with the nearest WAQI station as a backup, scored so comfortable weather ranks higher.' },
  { name: 'Crowding', weight: 10, desc: 'People per km² over each city’s Census area, from the 2011 Census and its District Census Handbooks, showing how much room you get to breathe. Less crowded scores higher.' },
];

const steps = [
  { title: 'Ask in plain language', desc: 'Tell us what matters, such as a city for your family or the cleanest air.' },
  { title: 'AI analysis', desc: 'We score each city on live air and weather data plus official statistics across five parameters.' },
  { title: 'Get recommendations', desc: 'Receive a 0–100 livability score with a detailed breakdown per city.' },
  { title: 'Compare and decide', desc: 'Put cities side by side and read an AI summary to make the call.' },
];

const exampleQuestions = [
  'Suggest a city for my family',
  'Which city has the cleanest air?',
  'Best cities for retirees',
  'Compare Mumbai vs Bengaluru',
];

const ProductPreview = lazy(() => import('../components/landing/ProductPreview'));

/** Loads the preview (and Chart.js with it) only when the visitor scrolls near it, keeping the first load light. */
const PreviewSlot = () => {
  const ref = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(typeof IntersectionObserver === 'undefined');

  useEffect(() => {
    const el = ref.current;
    if (visible || !el) return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          setVisible(true);
          observer.disconnect();
        }
      },
      { rootMargin: '400px' }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [visible]);

  return (
    <div ref={ref} className="min-h-[700px]">
      {visible && (
        <Suspense fallback={<div className="glass-card h-[640px] animate-pulse" aria-hidden="true" />}>
          <ProductPreview />
        </Suspense>
      )}
    </div>
  );
};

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
      <section id="preview" className="relative z-10 px-4 max-w-5xl mx-auto pb-12 sm:pb-16">
        <PreviewSlot />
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
        <p className="mt-6 text-sm sm:text-base text-slate-600 dark:text-slate-400 max-w-xl mx-auto leading-relaxed">
          It remembers what you are discussing, so follow-ups like &ldquo;show me the detailed breakdown&rdquo; just work.
          Answers come with score cards and comparison charts, it understands names like Bangalore or Bombay, and if
          it is unsure which city you mean, it asks.
        </p>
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
          HabitatIQ combines transparent rule-based scoring with AI-generated insights. Air quality and temperature are
          live from Open-Meteo and refreshed about every hour. If Open-Meteo cannot answer, the nearest World Air Quality
          Index (WAQI) station is used instead. Crime comes from the National Crime Records Bureau's Crime in India 2024,
          and literacy, population and density from the 2011 Census and its District Census Handbooks. Those are fixed
          figures, so they do not change from day to day. A few cities' crime figures are marked approximate where NCRB
          publishes no city figure.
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
