import { describe, expect, it } from 'vitest';
import { getScoreBand, toPercent } from './scoreBand';

describe('getScoreBand', () => {
  it.each([
    [100, 'Excellent'],
    [80, 'Excellent'],
    [79, 'Good'],
    [60, 'Good'],
    [59, 'Fair'],
    [40, 'Fair'],
    [39, 'Poor'],
    [0, 'Poor'],
  ])('puts %i in the %s band', (percent, label) => {
    expect(getScoreBand(percent).label).toBe(label);
  });
});

describe('toPercent', () => {
  it('turns points into a percentage of the parameter maximum', () => {
    expect(toPercent(15, 20)).toBe(75);
    expect(toPercent(5, 25)).toBe(20);
  });

  it('rounds to a whole number', () => {
    expect(toPercent(1, 3)).toBe(33);
    expect(toPercent(2, 3)).toBe(67);
  });

  // Reading points as a percentage once painted a 15/20 parameter as "Poor"; the two must be converted first.
  it('keeps points out of a small maximum from being mistaken for a poor percentage', () => {
    expect(getScoreBand(15).label).toBe('Poor');
    expect(getScoreBand(toPercent(15, 20)).label).toBe('Good');
  });
});
