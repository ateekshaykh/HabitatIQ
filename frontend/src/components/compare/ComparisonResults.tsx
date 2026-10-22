import ComparisonTable from './ComparisonTable';
import ComparisonChart from './ComparisonChart';
import AISummary from './AISummary';
import type { ComparisonResult } from '../../types';

/** Everything shown after a comparison runs. Also used by the landing page preview. */
const ComparisonResults = ({ data }: { data: ComparisonResult }) => (
  <div className="space-y-8 animate-fade-in-up">
    <ComparisonTable cities={data.cities} />

    {/* min-w-0 lets the chart shrink to a phone's width instead of stretching the whole page. */}
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <div className="min-w-0">
        <ComparisonChart cities={data.cities} />
      </div>
      <div className="min-w-0 [&>*]:h-full">
        <AISummary summary={data.ai_summary} />
      </div>
    </div>
  </div>
);

export default ComparisonResults;
