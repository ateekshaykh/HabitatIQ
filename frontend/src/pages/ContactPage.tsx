import { Link } from 'react-router-dom';
import LegalPage, { LegalList, LegalSection, legalLinkClass } from '../components/shared/LegalPage';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const CONTACT_EMAIL = 'atikk.shaikh25@gmail.com';

const ContactPage = () => {
  useDocumentTitle('Contact');

  return (
    <LegalPage
      title="Contact"
      updated="20 October 2026"
      intro="Questions, feedback or something that looks wrong? We would like to hear from you."
    >
      <LegalSection title="Email us">
        <p>
          Write to{' '}
          <a href={`mailto:${CONTACT_EMAIL}`} className={legalLinkClass}>{CONTACT_EMAIL}</a>.
        </p>
      </LegalSection>

      <LegalSection title="What helps us help you">
        <LegalList>
          <li><strong>Data looks wrong:</strong> tell us the city and the figure, and what you expected to see.</li>
          <li><strong>Something is broken:</strong> tell us which page, what you did and what happened.</li>
          <li>
            <strong>Privacy requests:</strong> quote the chat message or comparison you want removed. See the{' '}
            <Link to="/privacy" className={legalLinkClass}>Privacy Policy</Link> for what we store.
          </li>
          <li><strong>Anything else:</strong> licensing, partnerships or ideas are welcome too.</li>
        </LegalList>
      </LegalSection>
    </LegalPage>
  );
};

export default ContactPage;
