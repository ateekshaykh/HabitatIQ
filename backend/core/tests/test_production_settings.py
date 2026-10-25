import json
import os
import subprocess
import sys
from pathlib import Path

from django.test import SimpleTestCase, override_settings

from core.checks import admin_is_at_the_default_address

BACKEND_DIR = Path(__file__).resolve().parents[2]

READ_SETTINGS = (
    "import json; from django.conf import settings as s; "
    "print(json.dumps({k: getattr(s, k, None) for k in ("
    "'SECURE_SSL_REDIRECT','SESSION_COOKIE_SECURE','CSRF_COOKIE_SECURE','SECURE_HSTS_SECONDS',"
    "'SECURE_HSTS_INCLUDE_SUBDOMAINS','SECURE_PROXY_SSL_HEADER','ADMIN_URL')}))"
)


def load_settings(**env):
    """Settings are read once at import, so each environment is loaded in a fresh interpreter."""
    cleared = ('DJANGO_', 'ADMIN_URL', 'USE_POSTGRES', 'ALLOW_SQLITE', 'SENTRY_')
    full_env = {k: v for k, v in os.environ.items() if not k.startswith(cleared)}
    # RENDER makes the settings skip the project's .env file, so a developer's local values cannot change the result.
    full_env.update({'DJANGO_SETTINGS_MODULE': 'habitatiq.settings', 'RENDER': '1', **env})
    out = subprocess.run([sys.executable, '-c', 'import django; django.setup();' + READ_SETTINGS],
                         cwd=BACKEND_DIR, env=full_env, capture_output=True, text=True, check=True)
    return json.loads(out.stdout.strip().splitlines()[-1])


class ProductionSecuritySettingsTests(SimpleTestCase):
    PROD = {'DJANGO_DEBUG': 'False', 'DJANGO_SECRET_KEY': 'x' * 50, 'DJANGO_ALLOWED_HOSTS': 'api.example.com',
            'USE_POSTGRES': 'true'}

    def test_production_forces_https_and_secure_cookies(self):
        s = load_settings(**self.PROD)

        self.assertTrue(s['SECURE_SSL_REDIRECT'])
        self.assertTrue(s['SESSION_COOKIE_SECURE'])
        self.assertTrue(s['CSRF_COOKIE_SECURE'])
        self.assertEqual(s['SECURE_HSTS_SECONDS'], 31536000)
        self.assertEqual(s['SECURE_PROXY_SSL_HEADER'], ['HTTP_X_FORWARDED_PROTO', 'https'])

    def test_hsts_and_redirect_can_be_tuned_for_a_gradual_rollout(self):
        s = load_settings(**self.PROD, DJANGO_HSTS_SECONDS='3600', DJANGO_SECURE_SSL_REDIRECT='False')

        self.assertEqual(s['SECURE_HSTS_SECONDS'], 3600)
        self.assertFalse(s['SECURE_SSL_REDIRECT'])

    def test_debug_mode_stays_plain_http_for_local_development(self):
        s = load_settings(DJANGO_DEBUG='True')

        self.assertFalse(s['SECURE_SSL_REDIRECT'])
        self.assertFalse(s['SESSION_COOKIE_SECURE'])
        self.assertEqual(s['SECURE_HSTS_SECONDS'], 0)

    def test_admin_address_is_configurable_and_normalised(self):
        self.assertEqual(load_settings(DJANGO_DEBUG='True')['ADMIN_URL'], 'admin/')
        self.assertEqual(load_settings(DJANGO_DEBUG='True', ADMIN_URL='/manage-7f3k2')['ADMIN_URL'], 'manage-7f3k2/')


class ProductionDatabaseTests(SimpleTestCase):
    PROD = ProductionSecuritySettingsTests.PROD

    def test_production_refuses_to_start_on_sqlite(self):
        with self.assertRaises(subprocess.CalledProcessError) as raised:
            load_settings(**{**self.PROD, 'USE_POSTGRES': ''})

        self.assertIn('Production needs PostgreSQL', raised.exception.stderr)

    def test_sqlite_in_production_needs_an_explicit_opt_in(self):
        load_settings(**{**self.PROD, 'USE_POSTGRES': '', 'ALLOW_SQLITE_IN_PRODUCTION': 'True'})

    def test_production_with_postgres_starts(self):
        load_settings(**self.PROD)

    def test_debug_mode_may_use_sqlite(self):
        load_settings(DJANGO_DEBUG='True')


class SentrySettingsTests(SimpleTestCase):
    READ = (
        "import json, sentry_sdk; from django.conf import settings as s; o = sentry_sdk.get_client().options; "
        "print(json.dumps({'dsn': o['dsn'], 'pii': o['send_default_pii'], 'body': o['max_request_body_size'], "
        "'env': o['environment']}))"
    )

    def run_with(self, **env):
        full_env = {k: v for k, v in os.environ.items() if not k.startswith(('DJANGO_', 'SENTRY_'))}
        full_env.update({'DJANGO_SETTINGS_MODULE': 'habitatiq.settings', 'RENDER': '1', 'DJANGO_DEBUG': 'True', **env})
        out = subprocess.run([sys.executable, '-c', 'import django; django.setup();' + self.READ],
                             cwd=BACKEND_DIR, env=full_env, capture_output=True, text=True, check=True)
        return json.loads(out.stdout.strip().splitlines()[-1])

    def test_off_without_a_dsn(self):
        self.assertIsNone(self.run_with(SENTRY_DSN='')['dsn'])

    def test_on_with_a_dsn_never_sends_request_bodies_or_personal_data(self):
        options = self.run_with(SENTRY_DSN='https://key@o0.ingest.sentry.io/1')

        self.assertEqual(options['dsn'], 'https://key@o0.ingest.sentry.io/1')
        self.assertFalse(options['pii'])
        self.assertEqual(options['body'], 'never')


class AdminAddressCheckTests(SimpleTestCase):
    @override_settings(DEBUG=False, ADMIN_URL='admin/')
    def test_production_warns_when_admin_is_at_the_default_address(self):
        self.assertEqual([w.id for w in admin_is_at_the_default_address(None)], ['core.W002'])

    @override_settings(DEBUG=False, ADMIN_URL='manage-7f3k2/')
    def test_no_warning_for_a_custom_address(self):
        self.assertEqual(admin_is_at_the_default_address(None), [])

    @override_settings(DEBUG=True, ADMIN_URL='admin/')
    def test_no_warning_in_debug(self):
        self.assertEqual(admin_is_at_the_default_address(None), [])
