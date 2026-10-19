// One definition of what a score means, so colour is never the only signal:
// every band also has a word, shown wherever a score is coloured.
export interface ScoreBand {
  label: 'Excellent' | 'Good' | 'Fair' | 'Poor';
  /** Coloured text, dark enough on light glass (4.5:1) and bright enough on dark glass. */
  text: string;
  /** Soft badge: tinted background with matching text. */
  badge: string;
  /** Solid fill for bars and rings (3:1 against the track). */
  bar: string;
}

const EXCELLENT: ScoreBand = {
  label: 'Excellent',
  text: 'text-green-700 dark:text-green-400',
  badge: 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400',
  bar: 'bg-green-600 dark:bg-green-500',
};
const GOOD: ScoreBand = {
  label: 'Good',
  text: 'text-teal-700 dark:text-teal-400',
  badge: 'bg-teal-100 text-teal-800 dark:bg-teal-900/30 dark:text-teal-300',
  bar: 'bg-teal-600 dark:bg-teal-400',
};
const FAIR: ScoreBand = {
  label: 'Fair',
  text: 'text-yellow-700 dark:text-yellow-400',
  badge: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400',
  bar: 'bg-yellow-600 dark:bg-yellow-400',
};
const POOR: ScoreBand = {
  label: 'Poor',
  text: 'text-red-700 dark:text-red-400',
  badge: 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400',
  bar: 'bg-red-600 dark:bg-red-500',
};

/** Bands for a score out of 100. */
export const getScoreBand = (percent: number): ScoreBand =>
  percent >= 80 ? EXCELLENT : percent >= 60 ? GOOD : percent >= 40 ? FAIR : POOR;

/** Converts points out of a parameter's maximum into a 0-100 percentage. */
export const toPercent = (points: number, max: number): number => Math.round((points / max) * 100);
