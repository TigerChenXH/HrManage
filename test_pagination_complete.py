#!/usr/bin/env python3
"""
完整的分页功能测试脚本
全面测试HR管理系统各模块的分页功能
"""

import os
import sys
import django

# 添加项目路径
sys.path.append('/Users/jackson/myCode/HrManage')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_system.settings')
django.setup()

from django.core.paginator import Paginator
from django.test import RequestFactory
from django.contrib.auth.models import User
from departments.models import Department
from employees.models import Employee
from recruitment.models import JobPosition, Candidate, JobApplication, Interview
from salary.models import SalaryRecord, SalaryAdjustment
from attendance.models import AttendanceRecord, LeaveRequest, OvertimeRecord


def test_pagination_comprehensive():
    """全面测试分页功能"""
    print("🔍 开始全面测试HR管理系统分页功能...")
    
    # 测试数据统计
    stats = {
        'departments': Department.objects.count(),
        'employees': Employee.objects.count(),
        'positions': JobPosition.objects.count(),
        'candidates': Candidate.objects.count(),
        'applications': JobApplication.objects.count(),
        'interviews': Interview.objects.count(),
        'salary_records': SalaryRecord.objects.count(),
        'salary_adjustments': SalaryAdjustment.objects.count(),
        'attendance_records': AttendanceRecord.objects.count(),
        'leave_requests': LeaveRequest.objects.count(),
        'overtime_records': OvertimeRecord.objects.count(),
    }
    
    print("\n📊 数据统计:")
    total_records = 0
    for model_name, count in stats.items():
        print(f"  {model_name}: {count} 条记录")
        total_records += count
    
    print(f"\n📈 总计: {total_records} 条测试数据")
    
    # 分页测试
    print("\n🧪 分页功能测试:")
    
    test_cases = [
        (Department, "部门管理", 15),
        (Employee, "员工管理", 20),
        (JobPosition, "职位管理", 20),
        (Candidate, "候选人管理", 20),
        (JobApplication, "求职申请", 20),
        (Interview, "面试管理", 20),
        (SalaryRecord, "薪资记录", 20),
        (SalaryAdjustment, "薪资调整", 20),
        (AttendanceRecord, "考勤记录", 20),
        (LeaveRequest, "请假申请", 20),
        (OvertimeRecord, "加班申请", 10),  # 加班申请每页10条
    ]
    
    success_count = 0
    total_tests = len(test_cases)
    
    for model_class, model_name, page_size in test_cases:
        try:
            queryset = model_class.objects.all()
            count = queryset.count()
            
            if count == 0:
                print(f"  ❌ {model_name}: 无数据，无法测试分页")
                continue
            
            # 创建分页器
            paginator = Paginator(queryset, page_size)
            total_pages = paginator.num_pages
            
            # 测试第一页
            page1 = paginator.get_page(1)
            
            # 测试最后一页
            last_page = paginator.get_page(total_pages)
            
            # 验证分页功能
            assert page1.has_next() == (total_pages > 1)
            assert last_page.has_previous() == (total_pages > 1)
            assert page1.start_index() == 1
            assert last_page.end_index() == count
            
            print(f"  ✅ {model_name}: {count}条记录, {total_pages}页, 每页{page_size}条")
            success_count += 1
            
        except Exception as e:
            print(f"  ❌ {model_name}: 分页测试失败 - {e}")
    
    print(f"\n📊 分页测试结果: {success_count}/{total_tests} 个模块通过")
    
    # 模板验证
    print("\n🎨 模板分页功能验证:")
    
    template_pages = [
        "departments/list.html",
        "employees/list.html", 
        "recruitment/positions.html",
        "recruitment/candidates.html",
        "recruitment/applications.html",
        "recruitment/interviews.html",
        "salary/list.html",
        "salary/adjustments.html",
        "attendance/records.html",
        "attendance/leave_requests.html",
        "attendance/overtime_requests.html",
    ]
    
    for template in template_pages:
        template_path = f"/Users/jackson/myCode/HrManage/{template.replace('/', '/templates/')}"
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if 'page_obj.has_other_pages' in content and 'pagination' in content:
                    print(f"  ✅ {template}: 包含分页功能")
                else:
                    print(f"  ❌ {template}: 缺少分页功能")
        else:
            print(f"  ❓ {template}: 模板文件不存在")
    
    if success_count == total_tests:
        print("\n🎉 所有分页功能测试通过！")
        print("🚀 HR管理系统分页功能工作正常。")
    else:
        print("\n⚠️  部分分页功能存在问题，请检查。")
    
    return success_count == total_tests


if __name__ == "__main__":
    success = test_pagination_comprehensive()
    sys.exit(0 if success else 1)