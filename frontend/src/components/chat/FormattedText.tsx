import React from 'react';

/** Renders **bold** markers from the model as real bold text; everything else stays plain text. */
const FormattedText: React.FC<{ text: string }> = ({ text }) => (
  <>
    {text.split(/(\*\*[^*\n]+\*\*)/g).map((part, idx) =>
      part.startsWith('**') && part.endsWith('**') && part.length > 4 ? (
        <strong key={idx} className="font-semibold text-slate-900 dark:text-white">{part.slice(2, -2)}</strong>
      ) : (
        <React.Fragment key={idx}>{part}</React.Fragment>
      )
    )}
  </>
);

export default FormattedText;
