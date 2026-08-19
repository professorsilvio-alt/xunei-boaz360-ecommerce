import os
import sys
from pathlib import Path

# Add project root to sys.path for PythonAnywhere
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import create_app
from app.config import ProductionConfig

# WSGI application callable for PythonAnywhere and Gunicorn
application = create_app(ProductionConfig)

if __name__ == '__main__':
    application.run()
