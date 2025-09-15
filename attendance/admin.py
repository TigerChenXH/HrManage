"""
考勤管理模块的管理后台配置
"""

from django.contrib import admin
from .models import AttendanceRule, AttendanceRecord, LeaveType, LeaveRequest, OvertimeRecord


@admin.register(AttendanceRule)
class AttendanceRuleAdmin(admin.ModelAdmin):
    """考勤规则管理"""
    list_display = ['name', 'work_start_time', 'work_end_time', 'is_default', 'is_active']
    list_filter = ['is_default', 'is_active']
    search_fields = ['name']


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    """考勤记录管理"""
    list_display = [
        'employee', 'date', 'check_in_time', 'check_out_time', 
        'status', 'is_late', 'is_early_leave', 'work_hours'
    ]
    list_filter = ['status', 'is_late', 'is_early_leave', 'date']
    search_fields = ['employee__user__first_name', 'employee__user__last_name', 'employee__employee_id']
    date_hierarchy = 'date'
    ordering = ['-date', 'employee__employee_id']


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    """请假类型管理"""
    list_display = ['name', 'code', 'days_per_year', 'requires_approval', 'is_paid', 'is_active']
    list_filter = ['requires_approval', 'is_paid', 'is_active']
    search_fields = ['name', 'code']


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    """请假申请管理"""
    list_display = [
        'employee', 'leave_type', 'start_date', 'end_date', 
        'days', 'status', 'approver', 'created_at'
    ]
    list_filter = ['status', 'leave_type', 'start_date']
    search_fields = ['employee__user__first_name', 'employee__user__last_name', 'reason']
    date_hierarchy = 'start_date'
    ordering = ['-created_at']


@admin.register(OvertimeRecord)
class OvertimeRecordAdmin(admin.ModelAdmin):
    """加班记录管理"""
    list_display = [
        'employee', 'date', 'start_time', 'end_time', 
        'hours', 'status', 'approver', 'created_at'
    ]
    list_filter = ['status', 'date']
    search_fields = ['employee__user__first_name', 'employee__user__last_name', 'reason']
    date_hierarchy = 'date'
    ordering = ['-date']