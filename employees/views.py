"""
员工管理的业务逻辑视图
处理员工的增删改查、搜索、导入导出等操作
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse, HttpResponse
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.db import transaction
from datetime import date, datetime
import openpyxl
from openpyxl.styles import Font, Alignment
from io import BytesIO

from .models import Employee, EmployeeDocument
from .forms import EmployeeForm, EmployeeSearchForm, EmployeeDocumentForm
from departments.models import Department


@login_required
def employee_list(request):
    """
    员工列表页面
    支持搜索、筛选和分页
    """
    form = EmployeeSearchForm(request.GET or None)
    employees = Employee.objects.select_related('user', 'department', 'manager__user')
    
    # 搜索和筛选
    if form.is_valid():
        query = form.cleaned_data.get('query')
        department = form.cleaned_data.get('department')
        is_active = form.cleaned_data.get('is_active')
        
        if query:
            employees = employees.filter(
                Q(user__first_name__icontains=query) |
                Q(user__last_name__icontains=query) |
                Q(employee_id__icontains=query) |
                Q(position__icontains=query) |
                Q(phone__icontains=query)
            )
        
        if department:
            employees = employees.filter(department=department)
            
        if is_active:
            employees = employees.filter(is_active=is_active == '1')
    
    # 默认只显示在职员工
    if not request.GET.get('is_active'):
        employees = employees.filter(is_active=True)
    
    # 排序
    employees = employees.order_by('employee_id')
    
    # 分页
    paginator = Paginator(employees, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # 统计信息
    total_employees = Employee.objects.filter(is_active=True).count()
    total_departments = Department.objects.filter(is_active=True).count()
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'total_employees': total_employees,
        'total_departments': total_departments,
        'query_params': request.GET.urlencode(),
    }
    return render(request, 'employees/list.html', context)


@login_required
def employee_detail(request, pk):
    """
    员工详情页面
    """
    employee = get_object_or_404(Employee, pk=pk)
    
    # 获取员工的下属
    subordinates = employee.subordinates.filter(is_active=True).select_related('user')
    
    # 获取员工文档
    documents = employee.documents.all().order_by('-uploaded_at')
    
    # 获取考勤汇总（当前月）
    attendance_summary = employee.get_attendance_summary()
    
    context = {
        'employee': employee,
        'subordinates': subordinates,
        'documents': documents,
        'attendance_summary': attendance_summary,
    }
    return render(request, 'employees/detail.html', context)


@login_required
def employee_create(request):
    """
    创建员工页面
    """
    if request.method == 'POST':
        form = EmployeeForm(request.POST, is_edit=False)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # 创建用户账号
                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        first_name=form.cleaned_data['first_name'],
                        last_name=form.cleaned_data['last_name'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password1']
                    )
                    
                    # 创建员工信息
                    employee = form.save(commit=False)
                    employee.user = user
                    employee.save()
                    
                    messages.success(request, f'员工 "{employee.full_name}" 创建成功！')
                    return redirect('employees:detail', pk=employee.pk)
            except Exception as e:
                messages.error(request, f'创建员工失败：{str(e)}')
    else:
        form = EmployeeForm(is_edit=False)
        # 如果URL中有department参数，预设部门
        dept_id = request.GET.get('department')
        if dept_id:
            try:
                department = Department.objects.get(pk=dept_id, is_active=True)
                form.fields['department'].initial = department
            except Department.DoesNotExist:
                pass
    
    context = {
        'form': form,
        'title': '创建员工',
        'submit_text': '创建',
    }
    return render(request, 'employees/form.html', context)


@login_required
def employee_edit(request, pk):
    """
    编辑员工页面
    """
    employee = get_object_or_404(Employee, pk=pk)
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee, is_edit=True)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # 更新用户信息
                    user = employee.user
                    user.username = form.cleaned_data['username']
                    user.first_name = form.cleaned_data['first_name']
                    user.last_name = form.cleaned_data['last_name']
                    user.email = form.cleaned_data['email']
                    
                    # 如果提供了新密码，则更新密码
                    if form.cleaned_data['password1']:
                        user.set_password(form.cleaned_data['password1'])
                    
                    user.save()
                    
                    # 更新员工信息
                    employee = form.save()
                    
                    messages.success(request, f'员工 "{employee.full_name}" 信息更新成功！')
                    return redirect('employees:detail', pk=employee.pk)
            except Exception as e:
                messages.error(request, f'更新员工信息失败：{str(e)}')
    else:
        form = EmployeeForm(instance=employee, is_edit=True)
    
    context = {
        'form': form,
        'employee': employee,
        'title': f'编辑员工 - {employee.full_name}',
        'submit_text': '更新',
    }
    return render(request, 'employees/form.html', context)


@login_required
@require_http_methods(["POST"])
def employee_deactivate(request, pk):
    """
    员工离职处理
    """
    employee = get_object_or_404(Employee, pk=pk, is_active=True)
    
    leave_date = request.POST.get('leave_date')
    leave_reason = request.POST.get('leave_reason', '')
    
    try:
        if leave_date:
            employee.leave_date = datetime.strptime(leave_date, '%Y-%m-%d').date()
        else:
            employee.leave_date = date.today()
        
        employee.leave_reason = leave_reason
        employee.is_active = False
        employee.user.is_active = False
        employee.save()
        employee.user.save()
        
        return JsonResponse({
            'success': True,
            'message': f'员工 "{employee.full_name}" 离职处理完成！'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'离职处理失败：{str(e)}'
        })


@login_required
def employee_export(request):
    """
    导出员工信息到Excel
    """
    # 获取筛选条件
    form = EmployeeSearchForm(request.GET or None)
    employees = Employee.objects.select_related('user', 'department', 'manager__user')
    
    if form.is_valid():
        query = form.cleaned_data.get('query')
        department = form.cleaned_data.get('department')
        is_active = form.cleaned_data.get('is_active')
        
        if query:
            employees = employees.filter(
                Q(user__first_name__icontains=query) |
                Q(user__last_name__icontains=query) |
                Q(employee_id__icontains=query) |
                Q(position__icontains=query)
            )
        
        if department:
            employees = employees.filter(department=department)
            
        if is_active:
            employees = employees.filter(is_active=is_active == '1')
    
    # 创建Excel文件
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "员工信息"
    
    # 设置表头
    headers = [
        '工号', '姓名', '性别', '部门', '职位', '职级', '直属上级',
        '手机号码', '邮箱', '入职日期', '基本工资', '在职状态'
    ]
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    
    # 填充数据
    for row, employee in enumerate(employees, 2):
        ws.cell(row=row, column=1, value=employee.employee_id)
        ws.cell(row=row, column=2, value=employee.full_name)
        ws.cell(row=row, column=3, value=employee.get_gender_display())
        ws.cell(row=row, column=4, value=employee.department.name)
        ws.cell(row=row, column=5, value=employee.position)
        ws.cell(row=row, column=6, value=employee.level or '')
        ws.cell(row=row, column=7, value=employee.manager.full_name if employee.manager else '')
        ws.cell(row=row, column=8, value=employee.phone)
        ws.cell(row=row, column=9, value=employee.user.email)
        ws.cell(row=row, column=10, value=employee.hire_date.strftime('%Y-%m-%d'))
        ws.cell(row=row, column=11, value=float(employee.base_salary))
        ws.cell(row=row, column=12, value='在职' if employee.is_active else '离职')
    
    # 调整列宽
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # 生成响应
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="员工信息_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    
    return response


@login_required
def employee_import(request):
    """
    导入员工信息页面
    """
    if request.method == 'POST':
        if 'file' not in request.FILES:
            messages.error(request, '请选择要导入的Excel文件！')
            return redirect('employees:import')
        
        excel_file = request.FILES['file']
        
        try:
            wb = openpyxl.load_workbook(excel_file)
            ws = wb.active
            
            success_count = 0
            error_messages = []
            
            # 从第二行开始读取数据（第一行是表头）
            for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
                try:
                    if not row[0]:  # 如果工号为空，跳过
                        continue
                    
                    employee_id, name, gender, dept_name, position = row[:5]
                    
                    # 解析姓名
                    if len(name) >= 2:
                        last_name = name[0]
                        first_name = name[1:]
                    else:
                        last_name = ''
                        first_name = name
                    
                    # 查找部门
                    try:
                        department = Department.objects.get(name=dept_name, is_active=True)
                    except Department.DoesNotExist:
                        error_messages.append(f'第{row_num}行：部门"{dept_name}"不存在')
                        continue
                    
                    # 检查工号是否已存在
                    if Employee.objects.filter(employee_id=employee_id).exists():
                        error_messages.append(f'第{row_num}行：工号"{employee_id}"已存在')
                        continue
                    
                    # 创建用户账号
                    username = employee_id
                    if User.objects.filter(username=username).exists():
                        username = f"{employee_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                    
                    with transaction.atomic():
                        user = User.objects.create_user(
                            username=username,
                            first_name=first_name,
                            last_name=last_name,
                            password='123456'  # 默认密码
                        )
                        
                        employee = Employee.objects.create(
                            user=user,
                            employee_id=employee_id,
                            department=department,
                            position=position or '员工',
                            gender='M' if gender == '男' else 'F',
                            hire_date=date.today(),
                            phone='',
                            id_card=''
                        )
                        
                        success_count += 1
                
                except Exception as e:
                    error_messages.append(f'第{row_num}行：{str(e)}')
            
            if success_count > 0:
                messages.success(request, f'成功导入 {success_count} 名员工！')
            
            if error_messages:
                for msg in error_messages[:10]:  # 只显示前10个错误
                    messages.warning(request, msg)
                if len(error_messages) > 10:
                    messages.warning(request, f'还有 {len(error_messages) - 10} 个错误未显示...')
            
        except Exception as e:
            messages.error(request, f'导入失败：{str(e)}')
        
        return redirect('employees:list')
    
    return render(request, 'employees/import.html')


@login_required
def employee_statistics(request):
    """
    员工统计页面
    """
    # 基础统计
    total_employees = Employee.objects.filter(is_active=True).count()
    total_departments = Department.objects.filter(is_active=True).count()
    
    # 按部门统计
    dept_stats = []
    for dept in Department.objects.filter(is_active=True):
        employee_count = Employee.objects.filter(department=dept, is_active=True).count()
        if employee_count > 0:
            dept_stats.append({
                'name': dept.name,
                'count': employee_count
            })
    
    # 按性别统计
    gender_stats = [
        {'name': '男', 'count': Employee.objects.filter(is_active=True, gender='M').count()},
        {'name': '女', 'count': Employee.objects.filter(is_active=True, gender='F').count()},
    ]
    
    # 按学历统计
    education_stats = []
    for education_code, education_name in Employee.EDUCATION_CHOICES:
        count = Employee.objects.filter(is_active=True, education=education_code).count()
        if count > 0:
            education_stats.append({
                'name': education_name,
                'count': count
            })
    
    context = {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'dept_stats': dept_stats,
        'gender_stats': gender_stats,
        'education_stats': education_stats,
    }
    return render(request, 'employees/statistics.html', context)