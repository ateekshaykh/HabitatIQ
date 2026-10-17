import { Link } from 'react-router-dom';

const parameters = [
  { name: 'Air Quality', weight: 30, desc: 'Live AQI readings, scored so cleaner air ranks higher.' },
  { name: 'Safety', weight: 25, desc: 'Crime rates normalised across cities for a fair comparison.' },
  { name: 'Education', weight: 20, desc: 'Literacy levels as a signal of schooling and opportunity.' },
  { name: 'Climate', weight: 15, desc: 'Temperature comfort across the year.' },
  { name: 'Crowding', weight: 10, desc: 'Population density and how much room you get to breathe.' },
];

const steps = [
  { title: 'Pick your cities', desc: 'Choose two or more Indian cities you are considering.' },
  { title: 'See the scores', desc: 'Each city gets a 0–100 livability score with a full breakdown.' },
  { title: 'Ask the AI', desc: 'Get a plain-language summary or chat for tailored advice.' },
];

const LandingPage = () => {
  return (
    <div className="relative overflow-hidden">
      <div className="absolute top-0 -left-40 w-96 h-96 bg-indigo-500/30 rounded-full filter blur-3xl opacity-70" />
      <div className="absolute top-40 -right-40 w-96 h-96 bg-purple-500/30 rounded-full filter blur-3xl opacity-70" />

      {/* Hero */}
      <section className="relative z-10 text-center px-4 max-w-4xl mx-auto pt-24 pb-20">
        <span className="inline-block mb-6 px-4 py-1.5 rounded-full text-sm font-medium bg-indigo-100 text-indigo-700 dark:bg-indigo-900/50 dark:text-indigo-300">
          AI-powered city decision support
        </span>
        <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight mb-6 text-slate-900 dark:text-white">
          Find the city that <span className="gradient-text">fits your life</span>
        </h1>
        <p className="text-xl text-slate-600 dark:text-slate-300 mb-10 max-w-2xl mx-auto leading-relaxed">
          HabitatIQ scores and compares Indian cities on air quality, safety, education, climate and crowding, so
          moving decisions rest on data instead of guesswork.
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Link to="/app" className="btn-primary">Get Started</Link>
          <Link
            to="/compare"
            className="px-6 py-3 rounded-xl font-semibold border border-slate-300 dark:border-slate-600 text-slate-700 dark:text-slate-200 hover:bg-white/60 dark:hover:bg-slate-800/60 transition-colors"
          >
            Compare Cities
          </Link>
        </div>
      </section>

      {/* How it works */}
      <section className="relative z-10 px-4 max-w-5xl mx-auto py-16">
        <h2 className="text-3xl font-bold text-center text-slate-900 dark:text-white mb-12">How it works</h2>
        <div className="grid md:grid-cols-3 gap-6">
          {steps.map((s, i) => (
            <div key={s.title} className="glass-card p-8">
              <div className="w-10 h-10 rounded-full bg-gradient-to-r from-indigo-500 to-purple-600 text-white font-bold flex items-center justify-center mb-4">
                {i + 1}
              </div>
              <h3 className="text-xl font-bold text-slate-900 dark:text-white mb-2">{s.title}</h3>
              <p className="text-slate-600 dark:text-slate-400">{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Parameters */}
      <section className="relative z-10 px-4 max-w-5xl mx-auto py-16">
        <h2 className="text-3xl font-bold text-center text-slate-900 dark:text-white mb-4">
          Five parameters, one score
        </h2>
        <p className="text-center text-slate-600 dark:text-slate-400 mb-12 max-w-2xl mx-auto">
          Every city is scored out of 100, weighted by how much each factor shapes day-to-day living.
        </p>
        <div className="glass-card p-8 space-y-6">
          {parameters.map((p) => (
            <div key={p.name}>
              <div className="flex justify-between mb-1">
                <span className="font-semibold text-slate-900 dark:text-white">{p.name}</span>
                <span className="text-sm font-medium text-indigo-600 dark:text-indigo-400">{p.weight}%</span>
              </div>
              <div className="h-2 rounded-full bg-slate-200 dark:bg-slate-700 mb-2">
                <div
                  className="h-2 rounded-full bg-gradient-to-r from-indigo-500 to-purple-500"
                  style={{ width: `${p.weight * (100 / 30)}%` }}
                />
              </div>
              <p className="text-sm text-slate-600 dark:text-slate-400">{p.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="relative z-10 text-center px-4 max-w-3xl mx-auto py-20">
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
