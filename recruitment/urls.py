"""
招聘管理URL配置
"""

from django.urls import path
from . import views

app_name = 'recruitment'

urlpatterns = [
    # 职位管理
    path('positions/', views.job_positions, name='positions'),
    path('positions/create/', views.job_position_create, name='position_create'),
    path('positions/<int:pk>/edit/', views.job_position_edit, name='position_edit'),
    
    # 候选人管理
    path('candidates/', views.candidates, name='candidates'),
    path('candidates/create/', views.candidate_create, name='candidate_create'),
    path('candidates/<int:pk>/', views.candidate_detail, name='candidate_detail'),
    
    # 面试管理
    path('interviews/', views.interviews, name='interviews'),
    path('interviews/create/', views.interview_create, name='interview_create'),
    path('interviews/<int:pk>/edit/', views.interview_edit, name='interview_edit'),
    path('interviews/<int:pk>/feedback/', views.interview_feedback, name='interview_feedback'),
    
    # 求职申请
    path('applications/', views.job_applications, name='applications'),
    
    # 统计报表
    path('statistics/', views.recruitment_statistics, name='statistics'),
]