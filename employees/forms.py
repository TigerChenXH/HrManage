"""
员工管理的表单定义
用于员工信息的输入和验证
"""

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from departments.models import Department
from .models import Employee, EmployeeDocument


class EmployeeForm(forms.ModelForm):
    """
    员工信息表单
    """
    # 用户基本信息字段
    username = forms.CharField(
        label='用户名',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入用户名'
        })
    )
    first_name = forms.CharField(
        label='名',
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入名'
        })
    )
    last_name = forms.CharField(
        label='姓',
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入姓'
        })
    )
    email = forms.EmailField(
        label='工作邮箱',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入工作邮箱'
        })
    )
    password1 = forms.CharField(
        label='密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请输入密码'
        }),
        required=False
    )
    password2 = forms.CharField(
        label='确认密码',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '请再次输入密码'
        }),
        required=False
    )

    class Meta:
        model = Employee
        fields = [
            'employee_id', 'department', 'position', 'level', 'manager',
            'gender', 'birth_date', 'id_card', 'phone', 'address',
            'education', 'hire_date', 'probation_end_date', 'base_salary',
            'allowance', 'bonus'
        ]
        widgets = {
            'employee_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入工号'
            }),
            'department': forms.Select(attrs={'class': 'form-control'}),
            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入职位'
            }),
            'level': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入职级'
            }),
            'manager': forms.Select(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'id_card': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入身份证号'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入手机号码'
            }),
            'personal_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入个人邮箱'
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入家庭住址'
            }),
            'education': forms.Select(attrs={'class': 'form-control'}),
            'hire_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'probation_end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'base_salary': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入基本工资',
                'step': '0.01'
            }),
            'allowance': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入津贴补助',
                'step': '0.01'
            }),
            'bonus': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入奖金',
                'step': '0.01'
            }),
        }

    def __init__(self, *args, **kwargs):
        self.is_edit = kwargs.pop('is_edit', False)
        super().__init__(*args, **kwargs)
        
        # 设置部门选择范围
        self.fields['department'].queryset = Department.objects.filter(is_active=True)
        self.fields['department'].empty_label = "请选择部门"
        
        # 设置上级选择范围
        managers = Employee.objects.filter(is_active=True).select_related('user')
        if self.instance and self.instance.pk:
            # 排除自己
            managers = managers.exclude(pk=self.instance.pk)
        self.fields['manager'].queryset = managers
        self.fields['manager'].empty_label = "请选择直属上级"
        
        # 编辑模式下，用户信息字段不是必填
        if self.is_edit:
            self.fields['password1'].required = False
            self.fields['password2'].required = False
            if self.instance and self.instance.user:
                self.fields['username'].initial = self.instance.user.username
                self.fields['first_name'].initial = self.instance.user.first_name
                self.fields['last_name'].initial = self.instance.user.last_name
                self.fields['email'].initial = self.instance.user.email

    def clean_employee_id(self):
        """验证工号的唯一性"""
        employee_id = self.cleaned_data['employee_id']
        if Employee.objects.filter(employee_id=employee_id).exclude(
            pk=self.instance.pk if self.instance else None
        ).exists():
            raise forms.ValidationError('该工号已存在！')
        return employee_id

    def clean_id_card(self):
        """验证身份证号的唯一性"""
        id_card = self.cleaned_data['id_card']
        if Employee.objects.filter(id_card=id_card).exclude(
            pk=self.instance.pk if self.instance else None
        ).exists():
            raise forms.ValidationError('该身份证号已存在！')
        return id_card

    def clean_username(self):
        """验证用户名的唯一性"""
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exclude(
            pk=self.instance.user.pk if self.instance and self.instance.user else None
        ).exists():
            raise forms.ValidationError('该用户名已存在！')
        return username

    def clean(self):
        """表单整体验证"""
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        # 新建员工时，密码是必填的
        if not self.is_edit:
            if not password1:
                raise forms.ValidationError('新建员工时密码不能为空！')
            if password1 != password2:
                raise forms.ValidationError('两次输入的密码不一致！')
        else:
            # 编辑时，如果输入了密码，需要验证
            if password1 and password1 != password2:
                raise forms.ValidationError('两次输入的密码不一致！')
        
        return cleaned_data


class EmployeeSearchForm(forms.Form):
    """
    员工搜索表单
    """
    query = forms.CharField(
        label='搜索关键词',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '搜索员工姓名、工号、职位...'
        })
    )
    department = forms.ModelChoiceField(
        label='部门',
        queryset=Department.objects.filter(is_active=True),
        required=False,
        empty_label="所有部门",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    is_active = forms.ChoiceField(
        label='在职状态',
        choices=[('', '全部'), ('1', '在职'), ('0', '离职')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )


class EmployeeDocumentForm(forms.ModelForm):
    """
    员工文档表单
    """
    class Meta:
        model = EmployeeDocument
        fields = ['document_type', 'name', 'file', 'description']
        widgets = {
            'document_type': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '请输入文档名称'
            }),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请输入文档描述'
            }),
        }