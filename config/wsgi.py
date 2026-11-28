"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``
as well as ``app`` for serverless runtimes such as Vercel.
"""

import os
from pathlib import Path

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
app = application

if os.environ.get('VERCEL'):
    from django.conf import settings
    from django.core.management import call_command

    db_config = settings.DATABASES.get('default', {})
    if db_config.get('ENGINE') == 'django.db.backends.sqlite3':
        db_path = Path(db_config['NAME'])
        if not db_path.exists() or db_path.stat().st_size == 0:
            call_command('migrate', interactive=False, verbosity=0)
