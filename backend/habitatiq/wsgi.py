import os
from django.core.wsgi import get_wsgi_application
from whitenoise import WhiteNoise

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'habitatiq.settings')

application = get_wsgi_application()
# Add WhiteNoise for serving static files in production
static_root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'staticfiles')
if os.path.exists(static_root):
    application = WhiteNoise(application, root=static_root)
