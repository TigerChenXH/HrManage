"""
招聘管理模块的视图函数
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils import timezone
from datetime import date

from .models import JobPosition, Candidate, JobApplication, Interview, Offer
from .forms import (JobPositionForm, CandidateForm, JobApplicationForm,
                   InterviewForm, OfferForm, JobSearchForm, CandidateSearchForm)
from employees.models import Employee


@login_required
def job_positions(request):
    """职位管理"""
    form = JobSearchForm(request.GET or None)
    positions = JobPosition.objects.select_related('department', 'hiring_manager__user')
    
    # 搜索和筛选
    if form.is_valid():
        title = form.cleaned_data.get('title')
        department = form.cleaned_data.get('department')
        status = form.cleaned_data.get('status')
        
        if title:
            positions = positions.filter(title__icontains=title)
        
        if department:
            positions = positions.filter(department=department)
        
        if status:
            positions = positions.filter(status=status)
    
    positions = positions.order_by('-created_at')
    
    # 分页
    paginator = Paginator(positions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'query_params': request.GET.urlencode(),
    }
    return render(request, 'recruitment/positions.html', context)


@login_required
def job_position_create(request):
    """创建职位"""
    if request.method == 'POST':
        form = JobPositionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '职位创建成功！')
            return redirect('recruitment:positions')
    else:
        form = JobPositionForm()
    
    context = {
        'form': form,
        'title': '创建职位',
    }
    return render(request, 'recruitment/position_form.html', context)


@login_required
def job_position_edit(request, pk):
    """编辑职位"""
    position = get_object_or_404(JobPosition, pk=pk)
    
    if request.method == 'POST':
        form = JobPositionForm(request.POST, instance=position)
        if form.is_valid():
            form.save()
            messages.success(request, '职位更新成功！')
            return redirect('recruitment:positions')
    else:
        form = JobPositionForm(instance=position)
    
    context = {
        'form': form,
        'position': position,
        'title': '编辑职位',
    }
    return render(request, 'recruitment/position_form.html', context)


@login_required
def candidates(request):
    """候选人管理"""
    form = CandidateSearchForm(request.GET or None)
    candidates_list = Candidate.objects.all()
    
    # 搜索和筛选
    if form.is_valid():
        name = form.cleaned_data.get('name')
        email = form.cleaned_data.get('email')
        education = form.cleaned_data.get('education')
        experience_years = form.cleaned_data.get('experience_years')
        
        if name:
            candidates_list = candidates_list.filter(name__icontains=name)
        
        if email:
            candidates_list = candidates_list.filter(email__icontains=email)
        
        if education:
            candidates_list = candidates_list.filter(education=education)
        
        if experience_years is not None:
            candidates_list = candidates_list.filter(experience_years__gte=experience_years)
    
    candidates_list = candidates_list.order_by('-created_at')
    
    # 分页
    paginator = Paginator(candidates_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'query_params': request.GET.urlencode(),
    }
    return render(request, 'recruitment/candidates.html', context)


@login_required
def candidate_create(request):
    """创建候选人"""
    if request.method == 'POST':
        form = CandidateForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, '候选人创建成功！')
            return redirect('recruitment:candidates')
    else:
        form = CandidateForm()
    
    context = {
        'form': form,
        'title': '添加候选人',
    }
    return render(request, 'recruitment/candidate_form.html', context)


@login_required
def candidate_detail(request, pk):
    """候选人详情"""
    candidate = get_object_or_404(Candidate, pk=pk)
    applications = candidate.applications.select_related('position__department').order_by('-applied_date')
    
    context = {
        'candidate': candidate,
        'applications': applications,
    }
    return render(request, 'recruitment/candidate_detail.html', context)


@login_required
def interviews(request):
    """面试安排"""
    interviews_list = Interview.objects.select_related(
        'application__candidate', 'application__position', 'interviewer__user'
    ).order_by('-scheduled_date', '-scheduled_time')
    
    # 分页
    paginator = Paginator(interviews_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'query_params': request.GET.urlencode(),
    }
    return render(request, 'recruitment/interviews.html', context)


@login_required
def interview_create(request):
    """创建面试安排"""
    if request.method == 'POST':
        form = InterviewForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '面试安排创建成功！')
            return redirect('recruitment:interviews')
    else:
        form = InterviewForm()
    
    context = {
        'form': form,
        'title': '安排面试',
    }
    return render(request, 'recruitment/interview_form.html', context)


@login_required
def interview_edit(request, pk):
    """编辑面试安排"""
    interview = get_object_or_404(Interview, pk=pk)
    
    if request.method == 'POST':
        form = InterviewForm(request.POST, instance=interview)
        if form.is_valid():
            form.save()
            messages.success(request, '面试安排更新成功！')
            return redirect('recruitment:interviews')
    else:
        form = InterviewForm(instance=interview)
    
    context = {
        'form': form,
        'interview': interview,
        'title': '编辑面试安排',
    }
    return render(request, 'recruitment/interview_form.html', context)


@login_required
def interview_feedback(request, pk):
    """面试反馈"""
    interview = get_object_or_404(Interview, pk=pk)
    
    if request.method == 'POST':
        # 更新面试状态和反馈
        interview.status = request.POST.get('status', interview.status)
        interview.feedback = request.POST.get('feedback', '')
        interview.technical_score = request.POST.get('technical_score') or None
        interview.communication_score = request.POST.get('communication_score') or None
        interview.cultural_fit_score = request.POST.get('cultural_fit_score') or None
        interview.overall_impression = request.POST.get('overall_impression', '')
        interview.recommendation = request.POST.get('recommendation', '')
        interview.save()
        
        # 更新申请状态
        if interview.status == 'COMPLETED':
            interview.application.status = 'INTERVIEWED'
            # 计算面试评分
            scores = [s for s in [interview.technical_score, interview.communication_score, interview.cultural_fit_score] if s]
            if scores:
                interview.application.interview_score = sum(scores) // len(scores)
            interview.application.save()
        
        messages.success(request, '面试反馈提交成功！')
        return redirect('recruitment:interviews')
    
    context = {
        'interview': interview,
    }
    return render(request, 'recruitment/interview_feedback.html', context)


@login_required
def job_applications(request):
    """求职申请列表"""
    applications = JobApplication.objects.select_related(
        'candidate', 'position__department'
    ).order_by('-applied_date')
    
    # 分页
    paginator = Paginator(applications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'query_params': request.GET.urlencode(),
    }
    return render(request, 'recruitment/applications.html', context)


@login_required
def recruitment_statistics(request):
    """招聘统计"""
    today = date.today()
    
    # 统计数据
    stats = {
        'total_positions': JobPosition.objects.count(),
        'active_positions': JobPosition.objects.filter(status='PUBLISHED').count(),
        'total_candidates': Candidate.objects.count(),
        'total_applications': JobApplication.objects.count(),
        'pending_applications': JobApplication.objects.filter(status='SUBMITTED').count(),
        'scheduled_interviews': Interview.objects.filter(status='SCHEDULED').count(),
        'pending_offers': Offer.objects.filter(status='SENT').count(),
    }
    
    # 部门招聘统计
    from departments.models import Department
    dept_stats = []
    for dept in Department.objects.filter(is_active=True):
        dept_positions = JobPosition.objects.filter(department=dept)
        if dept_positions.exists():
            dept_stats.append({
                'name': dept.name,
                'positions': dept_positions.count(),
                'active_positions': dept_positions.filter(status='PUBLISHED').count(),
                'applications': JobApplication.objects.filter(position__department=dept).count(),
            })
    
    context = {
        'stats': stats,
        'dept_stats': dept_stats,
    }
    return render(request, 'recruitment/statistics.html', context)