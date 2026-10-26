import { defineConfig, loadEnv, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';
import { sentryVitePlugin } from '@sentry/vite-plugin';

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

// The pages a search engine should know about. City pages are loaded from the API, so they are not listed.
const SITEMAP_PATHS = ['/', '/app', '/compare', '/chat', '/privacy', '/licensing', '/contact'];

// Emits robots.txt and sitemap.xml at build time, since both need the site's absolute URL. The Vercel catch-all
// rewrite only applies when no file exists at the path, so these real files are served as they are.
const seoFilesPlugin = (siteUrl: string): Plugin => ({
  name: 'seo-files',
  generateBundle() {
    const site = siteUrl.replace(/\/$/, '');
    const robotsLines = ['User-agent: *', 'Allow: /', ...(site ? [`Sitemap: ${site}/sitemap.xml`] : [])];
    this.emitFile({ type: 'asset', fileName: 'robots.txt', source: `${robotsLines.join('\n')}\n` });
    if (!site) return; // A sitemap needs absolute URLs.
    const urls = SITEMAP_PATHS.map((path) => `  <url><loc>${site}${path}</loc></url>`).join('\n');
    const sitemap = [
      '<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
      urls,
      '</urlset>',
      '',
    ].join('\n');
    this.emitFile({ type: 'asset', fileName: 'sitemap.xml', source: sitemap });
  },
});

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '');
  const siteUrl =
    env.VITE_SITE_URL ||
    (env.VERCEL_PROJECT_PRODUCTION_URL ? `https://${env.VERCEL_PROJECT_PRODUCTION_URL}` : '');

  // Vercel sets this on every deploy. The same value tags events in the app and the uploaded source maps.
  const release = env.VERCEL_GIT_COMMIT_SHA || '';

  return {
    define: { __SENTRY_RELEASE__: JSON.stringify(release) },
    plugins: [
      react(),
      siteUrlPlugin(siteUrl),
      seoFilesPlugin(siteUrl),
      // Uploads source maps so production stack traces in Sentry show the original code. Only runs when
      // SENTRY_AUTH_TOKEN is set (a secret that belongs in the host's env settings, never in the repo), so
      // local builds and builds without the token skip it. The maps are deleted from dist after upload.
      ...(env.SENTRY_AUTH_TOKEN
        ? [
            sentryVitePlugin({
              authToken: env.SENTRY_AUTH_TOKEN,
              org: env.SENTRY_ORG || 'atik-shaikh-fq',
              project: env.SENTRY_PROJECT || 'habitatiq-frontend',
              url: env.SENTRY_URL || 'https://de.sentry.io',
              ...(release ? { release: { name: release } } : {}),
              sourcemaps: { filesToDeleteAfterUpload: ['./dist/**/*.map'] },
              errorHandler: (err) => {
                throw err;
              },
            }),
          ]
        : []),
    ],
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
      // Hidden maps exist only to be uploaded to Sentry (they are not referenced from the bundles), so they
      // are generated only when the upload is configured.
      sourcemap: env.SENTRY_AUTH_TOKEN ? 'hidden' : false,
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
