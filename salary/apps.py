"""
薪资管理应用配置
"""

from django.apps import AppConfig


class SalaryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'salary'
    verbose_name = '薪资管理'