import { describe, expect, it } from 'vitest';
import { crimeBasisNote, formatCrimeRate } from './crime';

describe('formatCrimeRate', () => {
  it('keeps one decimal for small rates and whole numbers for large ones', () => {
    expect(formatCrimeRate(5.84)).toBe('5.8');
    expect(formatCrimeRate(843.4)).toBe('843');
    expect(formatCrimeRate(1843)).toBe('1,843');
  });
});

describe('crimeBasisNote', () => {
  it('flags district and police-unit figures as approximate', () => {
    expect(crimeBasisNote('district')?.label).toBe('Approximate');
    expect(crimeBasisNote('police_unit')?.label).toBe('Approximate');
  });

  it('shows no note for NCRB city rates', () => {
    expect(crimeBasisNote('published')).toBeNull();
  });
});
