"""
员工管理URL配置
定义员工相关的路由规则
"""

from django.urls import path
from . import views

app_name = 'employees'

urlpatterns = [
    # 员工列表
    path('', views.employee_list, name='list'),
    
    # 员工详情
    path('<int:pk>/', views.employee_detail, name='detail'),
    
    # 创建员工
    path('create/', views.employee_create, name='create'),
    
    # 编辑员工
    path('<int:pk>/edit/', views.employee_edit, name='edit'),
    
    # 员工离职
    path('<int:pk>/deactivate/', views.employee_deactivate, name='deactivate'),
    
    # 导入导出
    path('export/', views.employee_export, name='export'),
    path('import/', views.employee_import, name='import'),
    
    # 统计报表
    path('statistics/', views.employee_statistics, name='statistics'),
]