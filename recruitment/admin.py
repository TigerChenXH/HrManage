"""
招聘管理模块的管理后台配置
"""

from django.contrib import admin
from .models import JobPosition, Candidate, JobApplication, Interview, Offer


@admin.register(JobPosition)
class JobPositionAdmin(admin.ModelAdmin):
    """职位管理"""
    list_display = [
        'title', 'code', 'department', 'hiring_manager', 
        'headcount', 'status', 'publish_date'
    ]
    list_filter = ['status', 'department', 'publish_date']
    search_fields = ['title', 'code', 'description']


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    """候选人管理"""
    list_display = [
        'name', 'email', 'phone', 'education', 'experience_years', 
        'current_company', 'created_at'
    ]
    list_filter = ['education', 'created_at']
    search_fields = ['name', 'email', 'phone', 'current_company']


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    """求职申请管理"""
    list_display = [
        'candidate', 'position', 'status', 'resume_score', 
        'interview_score', 'applied_date'
    ]
    list_filter = ['status', 'applied_date']
    search_fields = ['candidate__name', 'position__title']


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    """面试管理"""
    list_display = [
        'application', 'interview_type', 'round_number', 
        'scheduled_date', 'interviewer', 'status'
    ]
    list_filter = ['interview_type', 'status', 'scheduled_date']


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    """Offer管理"""
    list_display = [
        'application', 'offered_salary', 'status', 
        'sent_date', 'expiry_date'
    ]
    list_filter = ['status', 'sent_date']