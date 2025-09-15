"""
ASGI config for hr_system project.
HR管理系统的ASGI配置
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_system.settings')

application = get_asgi_application()