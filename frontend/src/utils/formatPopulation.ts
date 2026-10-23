/** A city's population the way Indian readers expect it: "31.2 lakh" or "1.24 crore". */
export const formatPopulation = (population: number): string => {
  if (population >= 10_000_000) {
    return `${Number((population / 10_000_000).toFixed(2))} crore`;
  }
  if (population >= 100_000) {
    return `${Number((population / 100_000).toFixed(1))} lakh`;
  }
  return population.toLocaleString('en-IN');
};
