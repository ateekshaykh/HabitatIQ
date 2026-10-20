import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';

interface LegalPageProps {
  title: string;
  intro?: string;
  updated: string;
  children: ReactNode;
}

/** Readable long-form layout shared by the Privacy, Licensing and Contact pages. */
const LegalPage = ({ title, intro, updated, children }: LegalPageProps) => (
  <div className="max-w-3xl mx-auto px-4 py-10 sm:py-14">
    <Link to="/" className="text-sm font-medium text-emerald-700 dark:text-emerald-400 hover:underline">
      &larr; Back to home
    </Link>
    <div className="glass-card p-6 sm:p-10 mt-4">
      <h1 className="text-3xl sm:text-4xl font-bold text-slate-900 dark:text-white">{title}</h1>
      <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">Last updated {updated}</p>
      {intro && <p className="mt-6 text-lg text-slate-600 dark:text-slate-300 leading-relaxed">{intro}</p>}
      <div className="mt-8 space-y-8">{children}</div>
    </div>
  </div>
);

export const LegalSection = ({ title, children }: { title: string; children: ReactNode }) => (
  <section>
    <h2 className="text-xl font-bold text-slate-900 dark:text-white mb-3">{title}</h2>
    <div className="space-y-3 text-slate-600 dark:text-slate-300 leading-relaxed">{children}</div>
  </section>
);

export const LegalList = ({ children }: { children: ReactNode }) => (
  <ul className="list-disc pl-6 space-y-2 marker:text-emerald-600 dark:marker:text-emerald-400">{children}</ul>
);

export const legalLinkClass =
  'font-medium text-emerald-700 dark:text-emerald-400 underline underline-offset-2 hover:no-underline';

export default LegalPage;
