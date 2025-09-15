"""
部门管理URL配置
定义部门相关的路由规则
"""

from django.urls import path
from . import views

app_name = 'departments'

urlpatterns = [
    # 部门列表
    path('', views.department_list, name='list'),
    
    # 部门详情
    path('<int:pk>/', views.department_detail, name='detail'),
    
    # 创建部门
    path('create/', views.department_create, name='create'),
    
    # 编辑部门
    path('<int:pk>/edit/', views.department_edit, name='edit'),
    
    # 删除部门
    path('<int:pk>/delete/', views.department_delete, name='delete'),
    
    # 部门统计
    path('statistics/', views.department_statistics, name='statistics'),
    
    # 部门图表数据API
    path('api/chart-data/', views.get_department_chart_data, name='chart_data'),
]