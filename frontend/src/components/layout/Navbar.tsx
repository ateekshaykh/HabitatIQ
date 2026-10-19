import { Link, useLocation } from 'react-router-dom';
import ThemeToggle from './ThemeToggle';
import { useState } from 'react';
import { logout, getToken } from '../../api/client';
import { preloadPage, pageForPath } from '../../pages/lazyPages';

const appLinks = [
  { to: '/app', label: 'Dashboard' },
  { to: '/compare', label: 'Compare' },
  { to: '/chat', label: 'Ask AI' },
];

// Section anchors on the landing page (ids live in LandingPage.tsx)
const landingLinks = [
  { href: '#preview', label: 'Preview' },
  { href: '#how-it-works', label: 'How it works' },
  { href: '#parameters', label: 'Parameters' },
  { href: '#data', label: 'Data' },
];

// Warm a page's chunk as soon as the pointer or keyboard focus reaches its link.
const preloadProps = (path: string) => {
  const page = pageForPath(path);
  return page ? { onMouseEnter: () => preloadPage(page), onFocus: () => preloadPage(page) } : {};
};

const linkClass =
  'block py-2 px-3 text-slate-900 rounded hover:bg-white/50 md:hover:bg-transparent md:hover:text-emerald-700 md:p-0 md:dark:hover:text-emerald-400 dark:text-white dark:hover:bg-white/10 dark:hover:text-white md:dark:hover:bg-transparent';

const Navbar = ({ showLinks = true }: { showLinks?: boolean }) => {
  const [isOpen, setIsOpen] = useState(false);
  const { pathname } = useLocation();
  const hasToken = !!getToken();
  const isLanding = pathname === '/';
  const hasMenu = isLanding || showLinks;
  const close = () => setIsOpen(false);

  return (
    <nav className="fixed w-full z-50 top-0 start-0 glass-nav">
      <div className="max-w-screen-xl flex flex-wrap items-center justify-between mx-auto p-4">
        <Link to="/" onClick={close} className="flex items-center space-x-3 rtl:space-x-reverse">
          <span className="self-center text-2xl font-bold whitespace-nowrap gradient-text">HabitatIQ</span>
        </Link>
        <div className="flex md:order-2 space-x-3 rtl:space-x-reverse items-center">
          {hasToken && (
            <button
              onClick={logout}
              className={`text-sm text-slate-500 hover:text-red-500 transition-colors ${isLanding ? 'hidden sm:inline' : ''}`}
            >
              Logout
            </button>
          )}
          <ThemeToggle />
          {isLanding && (
            <Link to="/app" {...preloadProps('/app')} className="btn-primary !px-4 !py-2 text-sm whitespace-nowrap">
              Launch App
            </Link>
          )}
          {hasMenu && (
            <button
              type="button"
              className="inline-flex items-center p-2 w-10 h-10 justify-center text-sm text-slate-500 rounded-lg md:hidden hover:bg-white/50 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 dark:text-slate-400 dark:hover:bg-white/10"
              aria-controls="navbar-sticky"
              aria-expanded={isOpen}
              onClick={() => setIsOpen(!isOpen)}
            >
              <span className="sr-only">Open main menu</span>
              <svg className="w-5 h-5" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 17 14">
                <path stroke="currentColor" strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M1 1h15M1 7h15M1 13h15" />
              </svg>
            </button>
          )}
        </div>
        {hasMenu && (
          <div
            className={`items-center justify-between w-full md:flex md:w-auto md:order-1 ${isOpen ? 'block' : 'hidden'}`}
            id="navbar-sticky"
          >
            <ul className="flex flex-col p-4 md:p-0 mt-4 font-medium rounded-lg glass-subtle md:space-x-8 rtl:space-x-reverse md:flex-row md:mt-0 md:border-0 md:bg-transparent md:backdrop-blur-none md:dark:bg-transparent">
              {isLanding
                ? landingLinks.map((l) => (
                    <li key={l.href}>
                      <a href={l.href} onClick={close} className={linkClass}>{l.label}</a>
                    </li>
                  ))
                : appLinks.map((l) => (
                    <li key={l.to}>
                      <Link to={l.to} onClick={close} {...preloadProps(l.to)} className={linkClass}>{l.label}</Link>
                    </li>
                  ))}
            </ul>
          </div>
        )}
      </div>
    </nav>
  );
};

export default Navbar;
