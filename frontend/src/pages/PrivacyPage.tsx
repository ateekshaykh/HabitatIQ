import { Link } from 'react-router-dom';
import LegalPage, { LegalList, LegalSection, legalLinkClass } from '../components/shared/LegalPage';
import { useDocumentTitle } from '../hooks/useDocumentTitle';

const PrivacyPage = () => {
  useDocumentTitle('Privacy Policy');

  return (
    <LegalPage
      title="Privacy Policy"
      updated="17 December 2026"
      intro="HabitatIQ helps you compare Indian cities. There are no user accounts and no advertising, and we try to keep what we collect to a minimum. This page explains what that is."
    >
      <LegalSection title="What we collect">
        <LegalList>
          <li>
            <strong>Chat messages.</strong> When you use Ask AI, the message you send and the answer you receive are stored
            on our server with a timestamp. They are not linked to a name, email address or account.
          </li>
          <li>
            <strong>Earlier messages, only to answer follow-ups.</strong> So that questions like &ldquo;what about their
            crime rate?&rdquo; make sense, your browser sends up to the last eight messages of the conversation along with
            each new one. They are used to work out the answer and are not stored again. Only the new message and its
            reply are saved.
          </li>
          <li>
            <strong>Comparisons.</strong> When you compare cities, we store which cities were compared, the generated
            summary and a timestamp.
          </li>
          <li>
            <strong>Your IP address, briefly.</strong> To limit abuse, the server uses your IP address to count requests
            (for example, chat messages per minute). These counters are kept in the server's memory, not in the database.
          </li>
        </LegalList>
        <p>
          Please do not type personal information, such as your name, address or phone number, into the chat. It is
          not needed to get recommendations.
        </p>
      </LegalSection>

      <LegalSection title="What is stored in your browser">
        <LegalList>
          <li><strong>Theme.</strong> Your light or dark choice, so the site looks the same next time.</li>
          <li>
            <strong>Access token.</strong> If the site is protected by an access code, a signed token is stored after you
            enter the code so you do not have to enter it on every visit. Using Logout removes it.
          </li>
        </LegalList>
        <p>
          Your current chat conversation is kept only in the page's memory, so it is still there if you open a city page
          and come back. It is not saved on your device, and it disappears when you refresh or close the tab.
        </p>
        <p>
          HabitatIQ does not set tracking cookies and does not use analytics or advertising tools. You can clear this
          data at any time from your browser's site settings.
        </p>
      </LegalSection>

      <LegalSection title="Other services involved">
        <LegalList>
          <li>
            <strong>Google Fonts.</strong> Your browser downloads the Outfit font from Google, which means Google receives
            your IP address and browser details, as it would for any site that uses Google Fonts.
          </li>
          <li>
            <strong>Open-Meteo.</strong> Our server requests live weather and air quality for each city from Open-Meteo.
            Only city coordinates are sent. Nothing about you is shared.
          </li>
          <li>
            <strong>World Air Quality Index (WAQI).</strong> If Open-Meteo cannot answer, our server asks WAQI for the
            nearest air quality station to a city. Only city coordinates and our own access token are sent. Nothing about
            you is shared.
          </li>
          <li>
            <strong>OpenAI.</strong> Only if the site is configured to use OpenAI for chat, the text of your message, plus up
            to the last six earlier messages of the conversation for context, is sent to OpenAI to generate the reply.
          </li>
          <li>
            <strong>TypeSafe.</strong> Only if the site is configured to use TypeSafe&rsquo;s Jev model, the text of your
            chat message and the names of the cities just discussed are sent to TypeSafe to work out what you are asking
            for.
          </li>
          <li>
            <strong>If neither is switched on,</strong> chat is answered by our own built-in rules and your messages are not
            sent to any AI service.
          </li>
          <li>
            <strong>Error monitoring (Sentry).</strong> If the site operator has turned it on, our server and the website in
            your browser send Sentry a report when something breaks, and may send timing information about some page loads
            and requests. This includes the error, the page address, your browser type and recent technical events. We set
            it up not to send your chat messages or cookies, and not to record your IP address.
          </li>
          <li>
            <strong>Hosting.</strong> The website, server and database are run with hosting providers such as Vercel,
            Render and Supabase, who process data on our behalf to keep the service running.
          </li>
        </LegalList>
      </LegalSection>

      <LegalSection title="How long we keep it">
        <p>
          Stored chat messages and comparisons are deleted automatically after 90 days. We do not sell this data
          or use it for advertising. Services such as OpenAI, TypeSafe and Sentry keep what they receive according to
          their own policies.
        </p>
      </LegalSection>

      <LegalSection title="Your choices">
        <LegalList>
          <li>Use the site without entering any personal details. Nothing on it requires them.</li>
          <li>Clear your browser's stored data to remove your theme and access token.</li>
          <li>
            Ask us to delete a chat message or comparison, or ask a question about this policy, by writing to us through
            the <Link to="/contact" className={legalLinkClass}>Contact page</Link>. Because messages are not tied to an
            account, please quote the text you want removed and roughly when you sent it.
          </li>
        </LegalList>
      </LegalSection>

      <LegalSection title="Changes to this policy">
        <p>
          If we change how HabitatIQ handles data, we will update this page and the date at the top.
        </p>
      </LegalSection>
    </LegalPage>
  );
};

export default PrivacyPage;
