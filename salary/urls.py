"""
薪资管理URL配置
"""

from django.urls import path
from . import views

app_name = 'salary'

urlpatterns = [
    # 薪资记录
    path('', views.salary_list, name='list'),
    path('create/', views.salary_record_create, name='record_create'),
    path('<int:pk>/calculate/', views.salary_record_calculate, name='record_calculate'),
    
    # 薪资结构
    path('structures/', views.salary_structures, name='structures'),
    path('structures/create/', views.salary_structure_create, name='structure_create'),
    path('structures/<int:pk>/edit/', views.salary_structure_edit, name='structure_edit'),
    
    # 工资周期
    path('periods/create/', views.payroll_period_create, name='period_create'),
    
    # 薪资调整
    path('adjustments/', views.salary_adjustments, name='adjustments'),
    path('adjustments/create/', views.salary_adjustment_create, name='adjustment_create'),
    
    # 统计报表
    path('statistics/', views.salary_statistics, name='statistics'),
]