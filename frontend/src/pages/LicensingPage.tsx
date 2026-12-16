import { Link } from 'react-router-dom';
import LegalPage, { LegalList, LegalSection, legalLinkClass } from '../components/shared/LegalPage';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const LICENCES = {
  mit: { name: 'MIT', url: 'https://opensource.org/license/mit' },
  bsd: { name: 'BSD 3-Clause', url: 'https://opensource.org/license/bsd-3-clause' },
  apache: { name: 'Apache 2.0', url: 'https://opensource.org/license/apache-2-0' },
  lgpl: { name: 'LGPL 3.0 (with exceptions)', url: 'https://www.gnu.org/licenses/lgpl-3.0.html' },
} as const;

type Project = { name: string; does: string; licence: keyof typeof LICENCES };

// Licences checked against the installed packages. Keep in step with frontend/package.json and requirements.txt.
const websiteProjects: Project[] = [
  { name: 'React', does: 'Builds the screens you see', licence: 'mit' },
  { name: 'React Router', does: 'Moves between pages', licence: 'mit' },
  { name: 'TanStack Query', does: 'Loads and remembers city data', licence: 'mit' },
  { name: 'Axios', does: 'Talks to our server', licence: 'mit' },
  { name: 'Chart.js', does: 'Draws the comparison chart', licence: 'mit' },
  { name: 'react-chartjs-2', does: 'Connects Chart.js to React', licence: 'mit' },
  { name: 'Sentry JavaScript SDK', does: 'Reports website errors when monitoring is switched on', licence: 'mit' },
  { name: 'Tailwind CSS', does: 'Styles the design', licence: 'mit' },
  { name: 'Vite', does: 'Builds the website', licence: 'mit' },
];

const serverProjects: Project[] = [
  { name: 'Django', does: 'Runs the server', licence: 'bsd' },
  { name: 'Django REST framework', does: 'Provides the data connections', licence: 'bsd' },
  { name: 'django-cors-headers', does: 'Controls which sites may use our data', licence: 'mit' },
  { name: 'Gunicorn', does: 'Serves the application', licence: 'mit' },
  { name: 'WhiteNoise', does: 'Serves static files', licence: 'mit' },
  { name: 'python-dotenv', does: 'Reads server settings', licence: 'bsd' },
  { name: 'psycopg2', does: 'Connects to the database', licence: 'lgpl' },
  { name: 'Requests', does: 'Fetches weather and air quality data', licence: 'apache' },
  { name: 'OpenAI Python library', does: 'Talks to OpenAI when AI answers are switched on', licence: 'apache' },
  { name: 'Sentry Python SDK', does: 'Reports server errors when monitoring is switched on', licence: 'mit' },
];

const ProjectTable = ({ caption, projects }: { caption: string; projects: Project[] }) => (
  <div className="overflow-x-auto rounded-xl border border-white/50 dark:border-white/10">
    <table className="w-full text-sm text-left">
      <caption className="sr-only">{caption}</caption>
      <thead className="text-xs uppercase tracking-wide text-slate-600 dark:text-slate-400 bg-white/30 dark:bg-white/5">
        <tr>
          <th scope="col" className="px-4 py-2">Project</th>
          <th scope="col" className="px-4 py-2">What it does for HabitatIQ</th>
          <th scope="col" className="px-4 py-2">Licence</th>
        </tr>
      </thead>
      <tbody>
        {projects.map((p) => (
          <tr key={p.name} className="border-t border-white/40 dark:border-white/10">
            <th scope="row" className="px-4 py-2 font-semibold text-slate-900 dark:text-white sm:whitespace-nowrap">{p.name}</th>
            <td className="px-4 py-2 text-slate-600 dark:text-slate-300">{p.does}</td>
            <td className="px-4 py-2 sm:whitespace-nowrap">
              <a href={LICENCES[p.licence].url} target="_blank" rel="noopener noreferrer" className={legalLinkClass}>
                {LICENCES[p.licence].name}
              </a>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
);

const LicensingPage = () => {
  useDocumentTitle('Licensing');

  return (
    <LegalPage
      title="Licensing"
      updated="17 December 2026"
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
            <strong>Backup air quality and temperature:</strong> when Open-Meteo cannot answer, readings come from the{' '}
            <a href="https://waqi.info/" target="_blank" rel="noopener noreferrer" className={legalLinkClass}>World Air Quality Index Project</a>{' '}
            (waqi.info), from the station nearest the city.
          </li>
          <li>
            <strong>Literacy, population and population density:</strong> figures compiled from the Census of India 2011
            (Primary Census Abstract and District Census Handbooks).
          </li>
          <li>
            <strong>Crime:</strong> National Crime Records Bureau (NCRB), Crime in India 2024. NCRB publishes city figures
            only for its metropolitan cities, so a few cities use NCRB's district-wise table and are marked approximate.
            NCRB cautions that crime figures alone should not be used to rank places.
          </li>
          <li>
            These are public statistics, and they are older than the live weather data.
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
        <p>
          HabitatIQ is built with open-source projects made by other people. Each one keeps its own licence, listed
          below. These licences belong to those projects only. They do not apply to HabitatIQ's own code, which is all
          rights reserved (see above).
        </p>
        <p>
          MIT, BSD and Apache 2.0 are permissive licences: anyone may use the software as long as the authors are
          credited. The LGPL, used by psycopg2, also allows it to be used inside other software, and we use it as
          published, without changes. Select a licence name to read it.
        </p>
        <h3 className="font-semibold text-slate-900 dark:text-white pt-2">Website (runs in your browser)</h3>
        <ProjectTable caption="Open-source projects used by the website" projects={websiteProjects} />
        <h3 className="font-semibold text-slate-900 dark:text-white pt-2">Server (runs behind the scenes)</h3>
        <ProjectTable caption="Open-source projects used by the server" projects={serverProjects} />
        <p>
          A few other build-time tools, such as TypeScript, are also open source. They help us make the site but are not
          part of what runs for you. We are grateful to the people who maintain all of these projects.
        </p>
      </LegalSection>
    </LegalPage>
  );
};

export default LicensingPage;
