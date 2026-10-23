import os

from django.conf import settings
from django.core.checks import Warning, register


HOSTING_MARKERS = ('RENDER', 'RAILWAY_ENVIRONMENT', 'FLY_APP_NAME', 'DYNO')


@register()
def hosted_app_is_on_sqlite(app_configs, **kwargs):
    """
    Warn when a hosted deployment is running on the SQLite file, which is erased on every restart and deploy.

    The settings only switch to PostgreSQL when USE_POSTGRES is exactly "true", so a missing variable (or one typed
    with quotes or a space) silently leaves the app on SQLite even though the Supabase variables are filled in.
    """
    if 'sqlite' not in settings.DATABASES['default']['ENGINE']:
        return []
    # Platforms that set one of these always erase the container's files on restart. Local development is left alone.
    if not any(os.environ.get(name) for name in HOSTING_MARKERS):
        return []
    return [
        Warning(
            'This deployment is using SQLite, so all data is lost on every restart and deploy.',
            hint=(
                'To use PostgreSQL set USE_POSTGRES to exactly true (no quotes, no spaces) together with the '
                f'POSTGRES_* variables. USE_POSTGRES is currently {os.environ.get("USE_POSTGRES")!r}.'
            ),
            id='core.W001',
        )
    ]
