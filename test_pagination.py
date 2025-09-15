#!/usr/bin/env python3
"""
分页功能测试脚本
测试HR管理系统各模块的分页功能
"""

import os
import sys
import django

# 添加项目路径
sys.path.append('/Users/jackson/myCode/HrManage')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_system.settings')
django.setup()

from django.core.paginator import Paginator
from departments.models import Department
from employees.models import Employee
from recruitment.models import JobPosition, Candidate, JobApplication, Interview
from salary.models import SalaryRecord, SalaryAdjustment
from attendance.models import AttendanceRecord, LeaveRequest


def test_pagination(model_class, model_name, page_size=20):
    """测试分页功能"""
    print(f"\n=== 测试 {model_name} 分页功能 ===")
    
    # 获取所有记录
    queryset = model_class.objects.all()
    total_count = queryset.count()
    print(f"总记录数: {total_count}")
    
    if total_count == 0:
        print("❌ 没有数据，无法测试分页")
        return False
    
    # 创建分页器
    paginator = Paginator(queryset, page_size)
    total_pages = paginator.num_pages
    print(f"每页 {page_size} 条，共 {total_pages} 页")
    
    # 测试第一页
    try:
        page1 = paginator.get_page(1)
        print(f"第1页: {page1.start_index()}-{page1.end_index()}")
        print(f"has_previous: {page1.has_previous()}")
        print(f"has_next: {page1.has_next()}")
        
        # 测试最后一页
        if total_pages > 1:
            last_page = paginator.get_page(total_pages)
            print(f"第{total_pages}页: {last_page.start_index()}-{last_page.end_index()}")
        
        print(f"✅ {model_name} 分页功能正常")
        return True
        
    except Exception as e:
        print(f"❌ {model_name} 分页功能错误: {e}")
        return False


def main():
    """主测试函数"""
    print("🔍 开始测试HR管理系统分页功能...")
    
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
    ]
    
    success_count = 0
    total_count = len(test_cases)
    
    for model_class, model_name, page_size in test_cases:
        if test_pagination(model_class, model_name, page_size):
            success_count += 1
    
    print(f"\n📊 测试结果: {success_count}/{total_count} 个模块分页功能正常")
    
    if success_count == total_count:
        print("🎉 所有分页功能测试通过！")
    else:
        print("⚠️  部分分页功能存在问题，请检查。")


if __name__ == "__main__":
    main()