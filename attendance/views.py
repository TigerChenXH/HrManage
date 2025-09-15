"""
考勤管理的业务逻辑视图
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Avg, Sum
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import date, datetime, timedelta
import calendar

from .models import (AttendanceRecord, LeaveRequest, LeaveType, 
                    OvertimeRecord, AttendanceRule)
from .forms import (AttendanceRecordForm, CheckInForm, CheckOutForm,
                   LeaveRequestForm, LeaveApprovalForm, OvertimeRequestForm,
                   OvertimeApprovalForm, AttendanceSearchForm)
from employees.models import Employee


@login_required
def attendance_dashboard(request):
    """
    考勤首页仪表板
    """
    today = date.today()
    
    # 检查当前用户是否有对应的Employee记录
    try:
        current_user_employee = Employee.objects.get(user=request.user, is_active=True)
    except Employee.DoesNotExist:
        # 如果是admin或其他没有Employee记录的用户，显示提示信息
        context = {
            'no_employee_record': True,
            'current_time': timezone.now(),
        }
        return render(request, 'attendance/dashboard.html', context)
    
    # 今日考勤记录
    today_record = AttendanceRecord.objects.filter(
        employee=current_user_employee, date=today
    ).first()
    
    # 本月考勤统计
    month_start = date(today.year, today.month, 1)
    month_records = AttendanceRecord.objects.filter(
        employee=current_user_employee,
        date__gte=month_start,
        date__lte=today
    )
    
    month_stats = {
        'total_days': month_records.count(),
        'present_days': month_records.filter(status='PRESENT').count(),
        'late_days': month_records.filter(is_late=True).count(),
        'early_leave_days': month_records.filter(is_early_leave=True).count(),
        'leave_days': month_records.filter(status='LEAVE').count(),
    }
    
    # 待审批的请假申请
    pending_leaves = LeaveRequest.objects.filter(
        employee__manager=current_user_employee,
        status='PENDING'
    ).count()
    
    # 待审批的加班申请
    pending_overtimes = OvertimeRecord.objects.filter(
        employee__manager=current_user_employee,
        status='PENDING'
    ).count()
    
    context = {
        'today_record': today_record,
        'month_stats': month_stats,
        'pending_leaves': pending_leaves,
        'pending_overtimes': pending_overtimes,
        'current_time': timezone.now(),
    }
    return render(request, 'attendance/dashboard.html', context)


@login_required
@require_http_methods(["POST"])
def check_in(request):
    """员工签到"""
    employee = get_object_or_404(Employee, user=request.user, is_active=True)
    today = date.today()
    
    # 检查今日是否已签到
    record, created = AttendanceRecord.objects.get_or_create(
        employee=employee,
        date=today,
        defaults={'check_in_time': timezone.now().time()}
    )
    
    if not created and record.check_in_time:
        return JsonResponse({
            'success': False,
            'message': '今日已经签到过了！'
        })
    
    form = CheckInForm(request.POST)
    if form.is_valid():
        record.check_in_time = form.cleaned_data['check_in_time']
        if form.cleaned_data['remarks']:
            record.remarks = form.cleaned_data['remarks']
        record.save()
        
        return JsonResponse({
            'success': True,
            'message': '签到成功！',
            'check_in_time': record.check_in_time.strftime('%H:%M')
        })
    else:
        return JsonResponse({
            'success': False,
            'message': '签到失败，请检查输入！'
        })


@login_required
@require_http_methods(["POST"])
def check_out(request):
    """员工签退"""
    employee = get_object_or_404(Employee, user=request.user, is_active=True)
    today = date.today()
    
    try:
        record = AttendanceRecord.objects.get(employee=employee, date=today)
    except AttendanceRecord.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': '请先签到！'
        })
    
    if record.check_out_time:
        return JsonResponse({
            'success': False,
            'message': '今日已经签退过了！'
        })
    
    form = CheckOutForm(request.POST)
    if form.is_valid():
        record.check_out_time = form.cleaned_data['check_out_time']
        if form.cleaned_data['remarks']:
            record.remarks += '\n' + form.cleaned_data['remarks']
        record.save()
        
        return JsonResponse({
            'success': True,
            'message': '签退成功！',
            'check_out_time': record.check_out_time.strftime('%H:%M'),
            'work_hours': float(record.work_hours)
        })
    else:
        return JsonResponse({
            'success': False,
            'message': '签退失败，请检查输入！'
        })


@login_required
def attendance_records(request):
    """考勤记录列表"""
    form = AttendanceSearchForm(request.GET or None)
    records = AttendanceRecord.objects.select_related('employee__user', 'employee__department')
    
    # 搜索和筛选
    if form.is_valid():
        employee = form.cleaned_data.get('employee')
        start_date = form.cleaned_data.get('start_date')
        end_date = form.cleaned_data.get('end_date')
        status = form.cleaned_data.get('status')
        
        if employee:
            records = records.filter(employee=employee)
        
        if start_date:
            records = records.filter(date__gte=start_date)
        
        if end_date:
            records = records.filter(date__lte=end_date)
        
        if status:
            records = records.filter(status=status)
    
    # 默认显示本月数据
    if not request.GET.get('start_date'):
        today = date.today()
        month_start = date(today.year, today.month, 1)
        records = records.filter(date__gte=month_start)
    
    records = records.order_by('-date', 'employee__employee_id')
    
    # 分页
    paginator = Paginator(records, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'query_params': request.GET.urlencode(),
    }
    return render(request, 'attendance/records.html', context)


@login_required
def leave_requests(request):
    """请假申请列表"""
    try:
        employee = Employee.objects.get(user=request.user, is_active=True)
        
        # 获取当前用户的请假申请
        my_requests = LeaveRequest.objects.filter(employee=employee).order_by('-created_at')
        
        # 获取需要审批的请假申请（如果是管理者）
        pending_approvals = LeaveRequest.objects.filter(
            employee__manager=employee,
            status='PENDING'
        ).select_related('employee__user', 'leave_type').order_by('-created_at')
        
        # 分页处理
        my_paginator = Paginator(my_requests, 10)  # 我的申请每页显示10条
        my_page_number = request.GET.get('my_page')
        my_page_obj = my_paginator.get_page(my_page_number)
        
        approval_paginator = Paginator(pending_approvals, 10)  # 待审批每页显示10条
        approval_page_number = request.GET.get('approval_page')
        approval_page_obj = approval_paginator.get_page(approval_page_number)
        
        context = {
            'my_page_obj': my_page_obj,
            'approval_page_obj': approval_page_obj,
            'query_params': request.GET.urlencode(),
        }
    except Employee.DoesNotExist:
        # 如果用户没有Employee记录，显示空列表
        context = {
            'my_page_obj': None,
            'approval_page_obj': None,
            'no_employee_record': True,
        }
    
    return render(request, 'attendance/leave_requests.html', context)


@login_required
def leave_request_create(request):
    """创建请假申请"""
    try:
        employee = Employee.objects.get(user=request.user, is_active=True)
    except Employee.DoesNotExist:
        messages.error(request, '您的账户尚未关联员工记录，无法提交请假申请。请联系管理员。')
        return redirect('attendance:leave_requests')
    
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave_request = form.save(commit=False)
            leave_request.employee = employee
            leave_request.save()
            
            messages.success(request, '请假申请提交成功，等待审批！')
            return redirect('attendance:leave_requests')
    else:
        form = LeaveRequestForm()
    
    context = {
        'form': form,
        'title': '申请请假',
    }
    return render(request, 'attendance/leave_request_form.html', context)


@login_required
def leave_request_approve(request, pk):
    """审批请假申请"""
    leave_request = get_object_or_404(LeaveRequest, pk=pk, status='PENDING')
    try:
        employee = Employee.objects.get(user=request.user, is_active=True)
    except Employee.DoesNotExist:
        messages.error(request, '您的账户尚未关联员工记录，无法进行审批。请联系管理员。')
        return redirect('attendance:leave_requests')
    
    # 检查权限：只有直属上级可以审批
    if leave_request.employee.manager != employee:
        messages.error(request, '您没有权限审批此请假申请！')
        return redirect('attendance:leave_requests')
    
    if request.method == 'POST':
        form = LeaveApprovalForm(request.POST, instance=leave_request)
        if form.is_valid():
            leave_request = form.save(commit=False)
            leave_request.approver = employee
            leave_request.approval_time = timezone.now()
            leave_request.save()
            
            # 如果批准，创建考勤记录
            if leave_request.status == 'APPROVED':
                current_date = leave_request.start_date
                while current_date <= leave_request.end_date:
                    AttendanceRecord.objects.update_or_create(
                        employee=leave_request.employee,
                        date=current_date,
                        defaults={'status': 'LEAVE'}
                    )
                    current_date += timedelta(days=1)
            
            messages.success(request, f'请假申请已{leave_request.get_status_display()}！')
            return redirect('attendance:leave_requests')
    else:
        form = LeaveApprovalForm(instance=leave_request)
    
    context = {
        'form': form,
        'leave_request': leave_request,
        'title': '审批请假申请',
    }
    return render(request, 'attendance/leave_approval_form.html', context)


@login_required
def overtime_requests(request):
    """加班申请列表"""
    try:
        employee = Employee.objects.get(user=request.user, is_active=True)
        
        # 获取当前用户的加班申请
        my_requests = OvertimeRecord.objects.filter(employee=employee).order_by('-created_at')
        
        # 获取需要审批的加班申请（如果是管理者）
        pending_approvals = OvertimeRecord.objects.filter(
            employee__manager=employee,
            status='PENDING'
        ).select_related('employee__user').order_by('-created_at')
        
        # 分页处理
        my_paginator = Paginator(my_requests, 10)  # 我的申请每页显示10条
        my_page_number = request.GET.get('my_page')
        my_page_obj = my_paginator.get_page(my_page_number)
        
        approval_paginator = Paginator(pending_approvals, 10)  # 待审批每页显示10条
        approval_page_number = request.GET.get('approval_page')
        approval_page_obj = approval_paginator.get_page(approval_page_number)
        
        context = {
            'my_page_obj': my_page_obj,
            'approval_page_obj': approval_page_obj,
            'query_params': request.GET.urlencode(),
        }
    except Employee.DoesNotExist:
        # 如果用户没有Employee记录，显示空列表
        context = {
            'my_page_obj': None,
            'approval_page_obj': None,
            'no_employee_record': True,
        }
    
    return render(request, 'attendance/overtime_requests.html', context)


@login_required
def overtime_request_create(request):
    """创建加班申请"""
    try:
        employee = Employee.objects.get(user=request.user, is_active=True)
    except Employee.DoesNotExist:
        messages.error(request, '您的账户尚未关联员工记录，无法提交加班申请。请联系管理员。')
        return redirect('attendance:overtime_requests')
    
    if request.method == 'POST':
        form = OvertimeRequestForm(request.POST)
        if form.is_valid():
            overtime_request = form.save(commit=False)
            overtime_request.employee = employee
            
            # 从表单的cleaned_data中获取计算的小时数
            overtime_request.hours = form.cleaned_data.get('hours', 0)
            overtime_request.save()
            
            messages.success(request, '加班申请提交成功，等待审批！')
            return redirect('attendance:overtime_requests')
    else:
        form = OvertimeRequestForm()
    
    context = {
        'form': form,
        'title': '申请加班',
    }
    return render(request, 'attendance/overtime_request_form.html', context)


@login_required
def overtime_request_approve(request, pk):
    """审批加班申请"""
    overtime_request = get_object_or_404(OvertimeRecord, pk=pk)
    
    # 检查当前用户是否有权限审批这个申请
    try:
        current_employee = Employee.objects.get(user=request.user, is_active=True)
        if overtime_request.employee.manager != current_employee:
            messages.error(request, '您没有权限审批这个加班申请。')
            return redirect('attendance:overtime_requests')
    except Employee.DoesNotExist:
        messages.error(request, '您的账户尚未关联员工记录，无法进行审批。')
        return redirect('attendance:overtime_requests')
    
    if request.method == 'POST':
        form = OvertimeApprovalForm(request.POST, instance=overtime_request)
        if form.is_valid():
            overtime_request = form.save(commit=False)
            overtime_request.approver = current_employee
            overtime_request.approval_time = timezone.now()
            overtime_request.save()
            
            # 如果批准，创建相应的考勤记录
            if overtime_request.status == 'APPROVED':
                AttendanceRecord.objects.update_or_create(
                    employee=overtime_request.employee,
                    date=overtime_request.date,
                    defaults={'status': 'OVERTIME'}
                )
            
            messages.success(request, f'加班申请已{overtime_request.get_status_display()}！')
            return redirect('attendance:overtime_requests')
    else:
        form = OvertimeApprovalForm(instance=overtime_request)
    
    context = {
        'form': form,
        'overtime_request': overtime_request,
        'title': '审批加班申请',
    }
    return render(request, 'attendance/overtime_approval_form.html', context)


@login_required
def attendance_statistics(request):
    """考勤统计报表"""
    today = date.today()
    
    # 月度统计
    month_start = date(today.year, today.month, 1)
    month_records = AttendanceRecord.objects.filter(date__gte=month_start, date__lte=today)
    
    month_stats = {
        'total_employees': Employee.objects.filter(is_active=True).count(),
        'total_records': month_records.count(),
        'present_count': month_records.filter(status='PRESENT').count(),
        'late_count': month_records.filter(is_late=True).count(),
        'early_leave_count': month_records.filter(is_early_leave=True).count(),
        'absent_count': month_records.filter(status='ABSENT').count(),
        'leave_count': month_records.filter(status='LEAVE').count(),
    }
    
    # 部门考勤统计
    from departments.models import Department
    dept_stats = []
    for dept in Department.objects.filter(is_active=True):
        dept_records = month_records.filter(employee__department=dept)
        dept_stats.append({
            'name': dept.name,
            'total': dept_records.count(),
            'present': dept_records.filter(status='PRESENT').count(),
            'late': dept_records.filter(is_late=True).count(),
            'absent': dept_records.filter(status='ABSENT').count(),
        })
    
    # 每日考勤趋势（最近30天）
    daily_stats = []
    for i in range(29, -1, -1):
        check_date = today - timedelta(days=i)
        day_records = AttendanceRecord.objects.filter(date=check_date)
        daily_stats.append({
            'date': check_date.strftime('%m-%d'),
            'present': day_records.filter(status='PRESENT').count(),
            'late': day_records.filter(is_late=True).count(),
            'absent': day_records.filter(status='ABSENT').count(),
        })
    
    context = {
        'month_stats': month_stats,
        'dept_stats': dept_stats,
        'daily_stats': daily_stats,
        'current_month': today.strftime('%Y年%m月'),
    }
    return render(request, 'attendance/statistics.html', context)