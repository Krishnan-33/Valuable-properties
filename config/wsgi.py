"""WSGI config for Valuable Properties."""
import os
import sys
from pathlib import Path
from django.core.wsgi import get_wsgi_application

BASE_DIR = Path(__file__).resolve().parent.parent
PY_DEPS = BASE_DIR / 'py_deps'
if PY_DEPS.exists():
    sys.path.insert(0, str(PY_DEPS))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
application = get_wsgi_application()
