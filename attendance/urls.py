"""
考勤管理URL配置
"""

from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    # 考勤首页
    path('', views.attendance_dashboard, name='dashboard'),
    
    # 签到签退
    path('checkin/', views.check_in, name='check_in'),
    path('checkout/', views.check_out, name='check_out'),
    
    # 考勤记录
    path('records/', views.attendance_records, name='records'),
    
    # 请假管理
    path('leaves/', views.leave_requests, name='leave_requests'),
    path('leaves/create/', views.leave_request_create, name='leave_request_create'),
    path('leaves/<int:pk>/approve/', views.leave_request_approve, name='leave_request_approve'),
    
    # 加班管理
    path('overtime/', views.overtime_requests, name='overtime_requests'),
    path('overtime/create/', views.overtime_request_create, name='overtime_request_create'),
    path('overtime/<int:pk>/approve/', views.overtime_request_approve, name='overtime_request_approve'),
    
    # 统计报表
    path('statistics/', views.attendance_statistics, name='statistics'),
]