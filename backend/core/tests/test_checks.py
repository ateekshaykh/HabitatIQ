from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from core.checks import hosted_app_is_on_sqlite

SQLITE = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': 'db.sqlite3'}}
POSTGRES = {'default': {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres'}}


class HostedSqliteCheckTests(SimpleTestCase):
    @override_settings(DATABASES=SQLITE)
    @patch.dict('os.environ', {'RENDER': 'true', 'USE_POSTGRES': ''}, clear=False)
    def test_warns_on_render_when_still_using_sqlite(self):
        warnings = hosted_app_is_on_sqlite(None)

        self.assertEqual([w.id for w in warnings], ['core.W001'])
        self.assertIn('lost on every restart', warnings[0].msg)
        self.assertIn("USE_POSTGRES is currently ''", warnings[0].hint)

    @override_settings(DATABASES=SQLITE)
    @patch.dict('os.environ', {'RENDER': 'true', 'USE_POSTGRES': '"true"'}, clear=False)
    def test_shows_the_mistyped_value_when_the_switch_has_quotes(self):
        warnings = hosted_app_is_on_sqlite(None)

        self.assertEqual(len(warnings), 1)
        self.assertIn('\'"true"\'', warnings[0].hint)

    @override_settings(DATABASES=POSTGRES)
    @patch.dict('os.environ', {'RENDER': 'true'}, clear=False)
    def test_quiet_when_postgres_is_in_use(self):
        self.assertEqual(hosted_app_is_on_sqlite(None), [])

    @override_settings(DATABASES=SQLITE)
    @patch.dict('os.environ', {}, clear=True)
    def test_quiet_for_local_development_on_sqlite(self):
        self.assertEqual(hosted_app_is_on_sqlite(None), [])

    @override_settings(DATABASES=SQLITE)
    @patch.dict('os.environ', {'POSTGRES_HOST': 'db.example.test'}, clear=True)
    def test_quiet_locally_even_with_postgres_variables_in_a_dot_env_file(self):
        self.assertEqual(hosted_app_is_on_sqlite(None), [])
