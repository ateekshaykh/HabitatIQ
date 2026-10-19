import { useEffect } from 'react';

export const SITE_NAME = 'HabitatIQ';
export const DEFAULT_TITLE = `${SITE_NAME} — AI-Powered Livability Assessment`;

/** Sets the browser tab title for the current page; omit the title for the site default. */
export const useDocumentTitle = (title?: string) => {
  useEffect(() => {
    document.title = title ? `${title} — ${SITE_NAME}` : DEFAULT_TITLE;
  }, [title]);
};
