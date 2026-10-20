import { lazy } from 'react';

// Each page is its own chunk, downloaded when first visited. The landing page stays in the main bundle.
const loaders = {
  app: () => import('./HomePage'),
  compare: () => import('./ComparePage'),
  chat: () => import('./ChatPage'),
  city: () => import('./CityDetailPage'),
  login: () => import('./LoginPage'),
  notFound: () => import('./NotFoundPage'),
  privacy: () => import('./PrivacyPage'),
  licensing: () => import('./LicensingPage'),
  contact: () => import('./ContactPage'),
};

export const HomePage = lazy(loaders.app);
export const ComparePage = lazy(loaders.compare);
export const ChatPage = lazy(loaders.chat);
export const CityDetailPage = lazy(loaders.city);
export const LoginPage = lazy(loaders.login);
export const NotFoundPage = lazy(loaders.notFound);
export const PrivacyPage = lazy(loaders.privacy);
export const LicensingPage = lazy(loaders.licensing);
export const ContactPage = lazy(loaders.contact);

export type PreloadablePage = 'app' | 'compare' | 'chat';

/** Starts downloading a page's chunk early (e.g. on link hover) so navigation feels instant. */
export const preloadPage = (page: PreloadablePage): void => {
  loaders[page]().catch(() => {
    // A failed preload is harmless; the real navigation will retry and surface any error.
  });
};

export const pageForPath = (path: string): PreloadablePage | undefined =>
  path === '/app' ? 'app' : path === '/compare' ? 'compare' : path === '/chat' ? 'chat' : undefined;
