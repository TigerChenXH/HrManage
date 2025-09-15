"""
部门管理模块的管理后台配置
"""

from django.contrib import admin
from .models import Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    """部门管理后台"""
    list_display = ['name', 'code', 'parent', 'manager', 'get_employee_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at', 'parent']
    search_fields = ['name', 'code', 'description']
    ordering = ['code']
    list_per_page = 20
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'code', 'parent', 'manager')
        }),
        ('详细信息', {
            'fields': ('description', 'phone', 'email', 'address')
        }),
        ('状态', {
            'fields': ('is_active',)
        }),
    )
    
    def get_employee_count(self, obj):
        """获取员工数量"""
        return obj.get_direct_employee_count()
    get_employee_count.short_description = '员工数量'