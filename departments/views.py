"""
部门管理的业务逻辑视图
处理部门的增删改查、统计等操作
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.contrib.auth.models import User
from .models import Department
from .forms import DepartmentForm


@login_required
def department_list(request):
    """
    部门列表页面
    支持搜索和分页
    """
    query = request.GET.get('q', '')
    departments = Department.objects.select_related('parent', 'manager').filter(is_active=True)
    
    if query:
        departments = departments.filter(
            Q(name__icontains=query) | 
            Q(code__icontains=query) |
            Q(description__icontains=query)
        )
    
    # 按层级和编码排序
    departments = departments.order_by('parent__name', 'code')
    
    # 分页
    paginator = Paginator(departments, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # 构建部门树状结构用于显示
    root_departments = Department.get_root_departments()
    department_tree = []
    for root in root_departments:
        department_tree.append(_build_department_tree(root))
    
    context = {
        'page_obj': page_obj,
        'department_tree': department_tree,
        'query': query,
        'total_count': departments.count(),
    }
    return render(request, 'departments/list.html', context)


def _build_department_tree(department, level=0):
    """构建部门树状结构的辅助函数"""
    tree_item = {
        'department': department,
        'level': level,
        'children': []
    }
    
    for child in department.children.filter(is_active=True).order_by('code'):
        tree_item['children'].append(_build_department_tree(child, level + 1))
    
    return tree_item


@login_required
def department_detail(request, pk):
    """
    部门详情页面
    显示部门基本信息、员工统计、子部门等
    """
    department = get_object_or_404(Department, pk=pk, is_active=True)
    
    # 获取子部门
    children = department.children.filter(is_active=True).order_by('code')
    
    # 获取部门员工（仅显示前10个）
    from employees.models import Employee
    employees = Employee.objects.filter(
        department=department, 
        is_active=True
    ).select_related('user')[:10]
    
    context = {
        'department': department,
        'children': children,
        'employees': employees,
        'employee_count': department.get_direct_employee_count(),
        'total_employee_count': department.get_employee_count(),
    }
    return render(request, 'departments/detail.html', context)


@login_required
def department_create(request):
    """
    创建部门页面
    """
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            department = form.save()
            messages.success(request, f'部门 "{department.name}" 创建成功！')
            return redirect('departments:detail', pk=department.pk)
    else:
        form = DepartmentForm()
    
    context = {
        'form': form,
        'title': '创建部门',
        'submit_text': '创建',
    }
    return render(request, 'departments/form.html', context)


@login_required
def department_edit(request, pk):
    """
    编辑部门页面
    """
    department = get_object_or_404(Department, pk=pk, is_active=True)
    
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            department = form.save()
            messages.success(request, f'部门 "{department.name}" 更新成功！')
            return redirect('departments:detail', pk=department.pk)
    else:
        form = DepartmentForm(instance=department)
    
    context = {
        'form': form,
        'department': department,
        'title': f'编辑部门 - {department.name}',
        'submit_text': '更新',
    }
    return render(request, 'departments/form.html', context)


@login_required
@require_http_methods(["DELETE"])
def department_delete(request, pk):
    """
    删除部门（软删除）
    """
    department = get_object_or_404(Department, pk=pk, is_active=True)
    
    # 检查是否有子部门
    if department.children.filter(is_active=True).exists():
        return JsonResponse({
            'success': False, 
            'message': '该部门下还有子部门，无法删除！'
        })
    
    # 检查是否有员工
    if department.get_direct_employee_count() > 0:
        return JsonResponse({
            'success': False, 
            'message': '该部门下还有员工，无法删除！'
        })
    
    department.is_active = False
    department.save()
    
    return JsonResponse({
        'success': True, 
        'message': f'部门 "{department.name}" 删除成功！'
    })


@login_required
def department_statistics(request):
    """
    部门统计页面
    显示各部门的员工数量、结构图表等
    """
    # 获取所有活跃部门的统计数据
    departments = Department.objects.filter(is_active=True).select_related('parent')
    
    # 计算各部门员工数量
    dept_stats = []
    for dept in departments:
        dept_stats.append({
            'name': dept.name,
            'code': dept.code,
            'level': dept.get_level(),
            'parent_name': dept.parent.name if dept.parent else '无',
            'direct_employees': dept.get_direct_employee_count(),
            'total_employees': dept.get_employee_count(),
            'manager': dept.manager.get_full_name() if dept.manager else '未设置',
        })
    
    # 按层级排序
    dept_stats.sort(key=lambda x: (x['level'], x['name']))
    
    context = {
        'dept_stats': dept_stats,
        'total_departments': len(dept_stats),
        'total_employees': sum(stat['direct_employees'] for stat in dept_stats),
    }
    return render(request, 'departments/statistics.html', context)


@login_required
def get_department_chart_data(request):
    """
    获取部门图表数据（用于ECharts）
    """
    departments = Department.objects.filter(is_active=True)
    
    # 饼图数据：各部门员工分布
    pie_data = []
    for dept in departments:
        count = dept.get_direct_employee_count()
        if count > 0:
            pie_data.append({
                'name': dept.name,
                'value': count
            })
    
    # 树状图数据：部门层级结构
    def build_tree_data(dept):
        return {
            'name': dept.name,
            'value': dept.get_direct_employee_count(),
            'children': [build_tree_data(child) for child in dept.children.filter(is_active=True)]
        }
    
    tree_data = []
    for root in Department.get_root_departments():
        tree_data.append(build_tree_data(root))
    
    return JsonResponse({
        'pie_data': pie_data,
        'tree_data': tree_data
    })