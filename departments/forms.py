"""
部门管理的表单定义
用于部门信息的输入和验证
"""

from django import forms
from django.contrib.auth.models import User
from .models import Department


class DepartmentForm(forms.ModelForm):
    """
    部门表单
    用于创建和编辑部门信息
    """
    
    class Meta:
        model = Department
        fields = ['name', 'code', 'parent', 'manager', 'description', 
                 'phone', 'email', 'address']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入部门名称'
            }),
            'code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入部门编码'
            }),
            'parent': forms.Select(attrs={
                'class': 'form-control'
            }),
            'manager': forms.Select(attrs={
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请输入部门描述'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入联系电话'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入部门邮箱'
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入办公地址'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # 过滤上级部门选项（排除自己和自己的子部门）
        departments = Department.objects.filter(is_active=True)
        if self.instance and self.instance.pk:
            # 排除自己和所有子部门
            exclude_ids = [self.instance.pk] + [child.pk for child in self.instance.get_all_children()]
            departments = departments.exclude(pk__in=exclude_ids)
        
        self.fields['parent'].queryset = departments
        self.fields['parent'].empty_label = "无上级部门"
        
        # 设置负责人选择范围（仅限员工用户）
        self.fields['manager'].queryset = User.objects.filter(
            is_active=True,
            employee__is_active=True
        ).distinct()
        self.fields['manager'].empty_label = "选择负责人"

    def clean_code(self):
        """验证部门编码的唯一性"""
        code = self.cleaned_data['code']
        if Department.objects.filter(code=code, is_active=True).exclude(pk=self.instance.pk if self.instance else None).exists():
            raise forms.ValidationError('该部门编码已存在！')
        return code

    def clean_name(self):
        """验证部门名称的唯一性"""
        name = self.cleaned_data['name']
        if Department.objects.filter(name=name, is_active=True).exclude(pk=self.instance.pk if self.instance else None).exists():
            raise forms.ValidationError('该部门名称已存在！')
        return name

    def clean(self):
        """表单整体验证"""
        cleaned_data = super().clean()
        parent = cleaned_data.get('parent')
        
        # 检查是否形成循环引用
        if parent and self.instance:
            current = parent
            while current:
                if current == self.instance:
                    raise forms.ValidationError('不能选择自己或子部门作为上级部门！')
                current = current.parent
        
        return cleaned_data