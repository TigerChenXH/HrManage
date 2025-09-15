"""
WSGI config for hr_system project.
HR管理系统的WSGI配置，用于部署
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_system.settings')

application = get_wsgi_application()