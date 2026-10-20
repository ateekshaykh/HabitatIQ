import { Link } from 'react-router-dom';

const Footer = () => {
  return (
    <>
      <footer className="glass-nav border-b-0 border-t mt-auto">
        <div className="mx-auto w-full max-w-screen-xl p-4 md:flex md:items-center md:justify-between">
          <span className="text-sm text-slate-500 sm:text-center dark:text-slate-400">© 2026 <Link to="/" className="hover:underline">HabitatIQ™</Link>. All Rights Reserved.
          </span>
          <ul className="flex flex-wrap items-center mt-3 text-sm font-medium text-slate-500 dark:text-slate-400 sm:mt-0">
              <li>
                  <Link to="/privacy" className="hover:underline me-4 md:me-6">Privacy Policy</Link>
              </li>
              <li>
                  <Link to="/licensing" className="hover:underline me-4 md:me-6">Licensing</Link>
              </li>
              <li>
                  <Link to="/contact" className="hover:underline">Contact</Link>
              </li>
          </ul>
        </div>
      </footer>
    </>
  );
};

export default Footer;
