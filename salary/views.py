"""
薪资管理模块的视图函数
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Avg, Count
from django.utils import timezone
from datetime import date
from decimal import Decimal

from .models import SalaryStructure, PayrollPeriod, SalaryRecord, SalaryAdjustment
from .forms import (SalaryStructureForm, PayrollPeriodForm, SalaryRecordForm, 
                   SalaryAdjustmentForm, SalarySearchForm)
from employees.models import Employee


@login_required
def salary_list(request):
    """薪资记录列表"""
    form = SalarySearchForm(request.GET or None)
    records = SalaryRecord.objects.select_related(
        'employee__user', 'employee__department', 'payroll_period', 'salary_structure'
    )
    
    # 搜索和筛选
    if form.is_valid():
        employee = form.cleaned_data.get('employee')
        payroll_period = form.cleaned_data.get('payroll_period')
        is_calculated = form.cleaned_data.get('is_calculated')
        is_paid = form.cleaned_data.get('is_paid')
        
        if employee:
            records = records.filter(employee=employee)
        
        if payroll_period:
            records = records.filter(payroll_period=payroll_period)
        
        if is_calculated is not None:
            records = records.filter(is_calculated=is_calculated)
        
        if is_paid is not None:
            records = records.filter(is_paid=is_paid)
    
    records = records.order_by('-payroll_period__year', '-payroll_period__month', 'employee__employee_id')
    
    # 分页
    paginator = Paginator(records, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'query_params': request.GET.urlencode(),
    }
    return render(request, 'salary/list.html', context)


@login_required
def salary_structures(request):
    """薪资结构管理"""
    structures = SalaryStructure.objects.filter(is_active=True).order_by('created_at')
    
    context = {
        'structures': structures,
    }
    return render(request, 'salary/structures.html', context)


@login_required
def salary_structure_create(request):
    """创建薪资结构"""
    if request.method == 'POST':
        form = SalaryStructureForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '薪资结构创建成功！')
            return redirect('salary:structures')
    else:
        form = SalaryStructureForm()
    
    context = {
        'form': form,
        'title': '创建薪资结构',
    }
    return render(request, 'salary/structure_form.html', context)


@login_required
def salary_structure_edit(request, pk):
    """编辑薪资结构"""
    structure = get_object_or_404(SalaryStructure, pk=pk)
    
    if request.method == 'POST':
        form = SalaryStructureForm(request.POST, instance=structure)
        if form.is_valid():
            form.save()
            messages.success(request, '薪资结构更新成功！')
            return redirect('salary:structures')
    else:
        form = SalaryStructureForm(instance=structure)
    
    context = {
        'form': form,
        'structure': structure,
        'title': '编辑薪资结构',
    }
    return render(request, 'salary/structure_form.html', context)


@login_required
def salary_statistics(request):
    """薪资统计报表"""
    today = date.today()
    
    # 获取当前月份的工资周期
    current_period = PayrollPeriod.objects.filter(
        year=today.year, month=today.month
    ).first()
    
    # 月度统计
    month_stats = {}
    if current_period:
        month_records = SalaryRecord.objects.filter(payroll_period=current_period)
        month_stats = {
            'total_employees': month_records.count(),
            'calculated_count': month_records.filter(is_calculated=True).count(),
            'paid_count': month_records.filter(is_paid=True).count(),
            'total_gross': month_records.aggregate(total=Sum('gross_salary'))['total'] or 0,
            'total_net': month_records.aggregate(total=Sum('net_salary'))['total'] or 0,
            'avg_gross': month_records.aggregate(avg=Avg('gross_salary'))['avg'] or 0,
            'avg_net': month_records.aggregate(avg=Avg('net_salary'))['avg'] or 0,
        }
    
    # 部门薪资统计
    from departments.models import Department
    dept_stats = []
    if current_period:
        for dept in Department.objects.filter(is_active=True):
            dept_records = SalaryRecord.objects.filter(
                payroll_period=current_period,
                employee__department=dept
            )
            if dept_records.exists():
                dept_stats.append({
                    'name': dept.name,
                    'employee_count': dept_records.count(),
                    'total_gross': dept_records.aggregate(total=Sum('gross_salary'))['total'] or 0,
                    'total_net': dept_records.aggregate(total=Sum('net_salary'))['total'] or 0,
                    'avg_gross': dept_records.aggregate(avg=Avg('gross_salary'))['avg'] or 0,
                })
    
    # 最近6个月的薪资趋势
    monthly_trends = []
    for i in range(6):
        target_date = date(today.year, today.month, 1)
        if today.month - i <= 0:
            target_date = date(today.year - 1, today.month - i + 12, 1)
        else:
            target_date = date(today.year, today.month - i, 1)
        
        period = PayrollPeriod.objects.filter(
            year=target_date.year, month=target_date.month
        ).first()
        
        if period:
            records = SalaryRecord.objects.filter(payroll_period=period)
            monthly_trends.append({
                'month': f"{target_date.year}-{target_date.month:02d}",
                'total_gross': records.aggregate(total=Sum('gross_salary'))['total'] or 0,
                'total_net': records.aggregate(total=Sum('net_salary'))['total'] or 0,
                'employee_count': records.count(),
            })
    
    monthly_trends.reverse()
    
    context = {
        'current_period': current_period,
        'month_stats': month_stats,
        'dept_stats': dept_stats,
        'monthly_trends': monthly_trends,
    }
    return render(request, 'salary/statistics.html', context)


@login_required
def payroll_period_create(request):
    """创建工资周期"""
    if request.method == 'POST':
        form = PayrollPeriodForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '工资周期创建成功！')
            return redirect('salary:list')
    else:
        form = PayrollPeriodForm()
    
    context = {
        'form': form,
        'title': '创建工资周期',
    }
    return render(request, 'salary/period_form.html', context)


@login_required
def salary_record_create(request):
    """创建薪资记录"""
    if request.method == 'POST':
        form = SalaryRecordForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '薪资记录创建成功！')
            return redirect('salary:list')
    else:
        form = SalaryRecordForm()
    
    context = {
        'form': form,
        'title': '创建薪资记录',
    }
    return render(request, 'salary/record_form.html', context)


@login_required
def salary_record_calculate(request, pk):
    """计算薪资记录"""
    record = get_object_or_404(SalaryRecord, pk=pk)
    
    if record.is_calculated:
        messages.warning(request, '该薪资记录已经计算过了！')
    else:
        record.calculate_salary()
        record.save()
        messages.success(request, '薪资计算完成！')
    
    return redirect('salary:list')


@login_required
def salary_adjustments(request):
    """薪资调整记录"""
    adjustments = SalaryAdjustment.objects.select_related(
        'employee__user', 'employee__department', 'approved_by__user'
    ).order_by('-effective_date')
    
    # 分页
    paginator = Paginator(adjustments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'query_params': request.GET.urlencode(),
    }
    return render(request, 'salary/adjustments.html', context)


@login_required
def salary_adjustment_create(request):
    """创建薪资调整"""
    if request.method == 'POST':
        form = SalaryAdjustmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '薪资调整记录创建成功！')
            return redirect('salary:adjustments')
    else:
        form = SalaryAdjustmentForm()
    
    context = {
        'form': form,
        'title': '创建薪资调整',
    }
    return render(request, 'salary/adjustment_form.html', context)