import { Link } from 'react-router-dom';
import LegalPage, { LegalList, LegalSection, legalLinkClass } from '../components/shared/LegalPage';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const LicensingPage = () => {
  useDocumentTitle('Licensing');

  return (
    <LegalPage
      title="Licensing"
      updated="20 October 2026"
      intro="Who owns what on HabitatIQ, and the data, fonts and open-source software it is built on."
    >
      <LegalSection title="HabitatIQ">
        <p>
          &copy; 2026 HabitatIQ&trade;. All rights reserved. The HabitatIQ name, logo, design and source code may not be
          copied, modified or redistributed without permission. To ask about other uses, please use the{' '}
          <Link to="/contact" className={legalLinkClass}>Contact page</Link>.
        </p>
      </LegalSection>

      <LegalSection title="Data sources">
        <LegalList>
          <li>
            <strong>Weather and air quality:</strong> data by{' '}
            <a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer" className={legalLinkClass}>Open-Meteo.com</a>,
            licensed under{' '}
            <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer" className={legalLinkClass}>CC BY 4.0</a>.
          </li>
          <li>
            <strong>Literacy, crime and population density:</strong> figures compiled from the Census of India 2011 and
            National Crime Records Bureau (NCRB) statistics. They are public statistics, and they are older than the live
            weather data.
          </li>
        </LegalList>
        <p>
          Scores and AI summaries are a guide to help you compare cities. They are not professional advice, so please
          check what matters most to you before making a decision.
        </p>
      </LegalSection>

      <LegalSection title="Fonts">
        <p>
          The Outfit typeface is provided by Google Fonts under the{' '}
          <a href="https://openfontlicense.org/" target="_blank" rel="noopener noreferrer" className={legalLinkClass}>SIL Open Font License 1.1</a>.
        </p>
      </LegalSection>

      <LegalSection title="Open-source software">
        <p>HabitatIQ is built with open-source software, each under its own licence:</p>
        <LegalList>
          <li>
            <strong>Website:</strong> React, React Router, Vite, Tailwind CSS, TanStack Query, Chart.js and Axios, all
            under the MIT licence.
          </li>
          <li>
            <strong>Server:</strong> Django and Django REST framework (BSD licence), plus the other packages listed in the
            project's <code className="text-sm">requirements.txt</code>, each under its own licence.
          </li>
        </LegalList>
        <p>We are grateful to the people who maintain these projects.</p>
      </LegalSection>
    </LegalPage>
  );
};

export default LicensingPage;
