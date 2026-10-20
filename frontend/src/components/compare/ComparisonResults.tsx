import ComparisonTable from './ComparisonTable';
import ComparisonChart from './ComparisonChart';
import AISummary from './AISummary';
import type { ComparisonResult } from '../../types';

/** Everything shown after a comparison runs. Also used by the landing page preview. */
const ComparisonResults = ({ data }: { data: ComparisonResult }) => (
  <div className="space-y-8 animate-fade-in-up">
    <ComparisonTable cities={data.cities} />

    <div className="grid lg:grid-cols-2 gap-8">
      <ComparisonChart cities={data.cities} />
      <AISummary summary={data.ai_summary} />
    </div>
  </div>
);

export default ComparisonResults;
