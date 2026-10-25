import { describe, expect, it } from 'vitest';
import { formatPopulation } from './formatPopulation';

describe('formatPopulation', () => {
  it('uses lakh from one lakh up', () => {
    expect(formatPopulation(3_120_000)).toBe('31.2 lakh');
    expect(formatPopulation(100_000)).toBe('1 lakh');
  });

  it('uses crore from one crore up', () => {
    expect(formatPopulation(12_400_000)).toBe('1.24 crore');
  });

  it('groups smaller numbers the Indian way', () => {
    expect(formatPopulation(99_999)).toBe('99,999');
    expect(formatPopulation(950)).toBe('950');
  });
});
