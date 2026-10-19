import { defineConfig, loadEnv, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';

// Link previews need absolute URLs. Use VITE_SITE_URL, or Vercel's production domain when building there.
// Without either, og:url is dropped and the image falls back to a relative path.
const siteUrlPlugin = (siteUrl: string): Plugin => ({
  name: 'site-url-in-html',
  transformIndexHtml(html) {
    const site = siteUrl.replace(/\/$/, '');
    const withUrl = site ? html : html.replace(/^.*og:url.*\r?\n/m, '');
    return withUrl.replace(/%SITE_URL%/g, site);
  },
});

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '');
  const siteUrl =
    env.VITE_SITE_URL ||
    (env.VERCEL_PROJECT_PRODUCTION_URL ? `https://${env.VERCEL_PROJECT_PRODUCTION_URL}` : '');

  return {
    plugins: [react(), siteUrlPlugin(siteUrl)],
    server: {
      host: '0.0.0.0',
      proxy: {
        '/api': {
          target: process.env.BACKEND_URL || 'http://localhost:8000',
          changeOrigin: true,
        },
      },
    },
    // Ensure proper base path for production
    base: '/',
    build: {
      rollupOptions: {
        output: {
          // Long-lived vendor chunks stay cached across deploys; chart.js is only pulled in by the Compare page.
          manualChunks: {
            'react-vendor': ['react', 'react-dom', 'react-router-dom'],
            'data-vendor': ['@tanstack/react-query', 'axios'],
          },
        },
      },
    },
  };
});
