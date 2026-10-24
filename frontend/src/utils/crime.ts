import type { LivabilityMetrics } from '../types';

/** A crime rate per 100k people for display: whole numbers once large, one decimal for small ones. */
export const formatCrimeRate = (n: number): string =>
  n.toLocaleString('en-IN', { maximumFractionDigits: n < 100 ? 1 : 0 });

/**
 * A note for crime figures that are not NCRB's own city rate, or null when they are.
 * NCRB publishes city rates only for its metropolitan cities; the rest come from its district-wise table.
 */
export const crimeBasisNote = (basis: LivabilityMetrics['crime_basis']): { label: string; detail: string } | null => {
  if (basis === 'district') {
    return {
      label: 'Approximate',
      detail: 'NCRB publishes no city figure here, so this is the whole district, rural areas included. Treat it as a rough guide.',
    };
  }
  if (basis === 'police_unit') {
    return {
      label: 'Approximate',
      detail: "NCRB's count for this city's police area divided by the city's 2011 population. The two boundaries may differ slightly.",
    };
  }
  return null;
};
