"""
部门管理数据模型
定义部门的数据结构，支持层级关系、负责人等信息
"""

from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Department(models.Model):
    """
    部门模型
    支持多级部门层级结构
    """
    name = models.CharField('部门名称', max_length=100, unique=True)
    code = models.CharField('部门编码', max_length=20, unique=True, 
                           help_text='部门唯一标识码')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, 
                              null=True, blank=True, 
                              verbose_name='上级部门',
                              related_name='children')
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, 
                               null=True, blank=True,
                               verbose_name='部门负责人',
                               related_name='managed_departments')
    description = models.TextField('部门描述', blank=True)
    phone = models.CharField('联系电话', max_length=20, blank=True)
    email = models.EmailField('部门邮箱', blank=True)
    address = models.CharField('办公地址', max_length=200, blank=True)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '部门'
        verbose_name_plural = '部门'
        ordering = ['code']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """获取部门详情页面URL"""
        return reverse('departments:detail', kwargs={'pk': self.pk})

    def get_full_name(self):
        """获取部门全称（包含父级部门）"""
        if self.parent:
            return f"{self.parent.get_full_name()} > {self.name}"
        return self.name

    def get_level(self):
        """获取部门层级"""
        level = 0
        parent = self.parent
        while parent:
            level += 1
            parent = parent.parent
        return level

    def get_employee_count(self):
        """获取部门员工数量（包含子部门）"""
        from employees.models import Employee
        count = Employee.objects.filter(department=self, is_active=True).count()
        for child in self.children.all():
            count += child.get_employee_count()
        return count

    def get_direct_employee_count(self):
        """获取部门直接员工数量（不包含子部门）"""
        from employees.models import Employee
        return Employee.objects.filter(department=self, is_active=True).count()

    def get_all_children(self):
        """获取所有子部门（递归）"""
        children = []
        for child in self.children.all():
            children.append(child)
            children.extend(child.get_all_children())
        return children

    @classmethod
    def get_root_departments(cls):
        """获取所有根部门（顶级部门）"""
        return cls.objects.filter(parent__isnull=True, is_active=True)