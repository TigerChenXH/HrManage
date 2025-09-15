"""
员工管理模块的管理后台配置
"""

from django.contrib import admin
from .models import Employee, EmployeeDocument


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    """员工管理后台"""
    list_display = [
        'employee_id', 'get_full_name', 'department', 'position', 
        'phone', 'hire_date', 'is_active'
    ]
    list_filter = ['is_active', 'department', 'gender', 'education', 'hire_date']
    search_fields = [
        'employee_id', 'user__first_name', 'user__last_name', 
        'user__username', 'phone', 'position'
    ]
    ordering = ['employee_id']
    list_per_page = 20
    
    fieldsets = (
        ('用户账号', {
            'fields': ('user',)
        }),
        ('基本信息', {
            'fields': ('employee_id', 'department', 'position', 'level', 'manager')
        }),
        ('个人信息', {
            'fields': (
                'gender', 'birth_date', 'id_card', 'phone', 'personal_email',
                'address', 'emergency_contact', 'emergency_phone'
            )
        }),
        ('教育信息', {
            'fields': ('education', 'school', 'major', 'marital_status')
        }),
        ('工作信息', {
            'fields': (
                'hire_date', 'probation_end_date', 'contract_start_date',
                'contract_end_date', 'base_salary'
            )
        }),
        ('状态信息', {
            'fields': ('is_active', 'leave_date', 'leave_reason')
        }),
        ('附加信息', {
            'fields': ('bio', 'skills', 'remarks')
        }),
    )
    
    def get_full_name(self, obj):
        """获取员工全名"""
        return obj.full_name
    get_full_name.short_description = '姓名'


@admin.register(EmployeeDocument)
class EmployeeDocumentAdmin(admin.ModelAdmin):
    """员工文档管理后台"""
    list_display = ['employee', 'document_type', 'name', 'uploaded_at', 'uploaded_by']
    list_filter = ['document_type', 'uploaded_at']
    search_fields = ['employee__user__first_name', 'employee__user__last_name', 'name']
    ordering = ['-uploaded_at']