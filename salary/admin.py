"""
薪资管理模块的管理后台配置
"""

from django.contrib import admin
from .models import SalaryStructure, PayrollPeriod, SalaryRecord, SalaryAdjustment


@admin.register(SalaryStructure)
class SalaryStructureAdmin(admin.ModelAdmin):
    """薪资结构管理"""
    list_display = ['name', 'code', 'base_salary_rate', 'performance_rate', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'code']


@admin.register(PayrollPeriod)
class PayrollPeriodAdmin(admin.ModelAdmin):
    """工资周期管理"""
    list_display = ['name', 'year', 'month', 'start_date', 'end_date', 'is_closed']
    list_filter = ['year', 'month', 'is_closed']
    ordering = ['-year', '-month']


@admin.register(SalaryRecord)
class SalaryRecordAdmin(admin.ModelAdmin):
    """工资记录管理"""
    list_display = [
        'employee', 'payroll_period', 'base_salary', 'gross_salary', 
        'net_salary', 'is_calculated', 'is_paid'
    ]
    list_filter = [
        'payroll_period__year', 'payroll_period__month', 
        'is_calculated', 'is_paid'
    ]
    search_fields = ['employee__user__first_name', 'employee__user__last_name']


@admin.register(SalaryAdjustment)
class SalaryAdjustmentAdmin(admin.ModelAdmin):
    """薪资调整管理"""
    list_display = [
        'employee', 'adjustment_type', 'old_salary', 'new_salary', 
        'adjustment_percentage', 'effective_date'
    ]
    list_filter = ['adjustment_type', 'effective_date']
    search_fields = ['employee__user__first_name', 'employee__user__last_name']