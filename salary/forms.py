"""
薪资管理模块的表单定义
"""

from django import forms
from django.utils import timezone
from datetime import date
from decimal import Decimal

from .models import SalaryStructure, PayrollPeriod, SalaryRecord, SalaryAdjustment
from employees.models import Employee


class SalaryStructureForm(forms.ModelForm):
    """薪资结构表单"""
    
    class Meta:
        model = SalaryStructure
        fields = [
            'name', 'code', 'base_salary_rate', 'performance_rate', 
            'allowance_rate', 'overtime_hourly_rate', 'pension_rate',
            'medical_rate', 'unemployment_rate', 'housing_fund_rate', 
            'description', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'base_salary_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001',
                'min': '0',
                'max': '1'
            }),
            'performance_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001',
                'min': '0',
                'max': '1'
            }),
            'allowance_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001',
                'min': '0',
                'max': '1'
            }),
            'overtime_hourly_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '1'
            }),
            'pension_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001',
                'min': '0',
                'max': '0.5'
            }),
            'medical_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001',
                'min': '0',
                'max': '0.5'
            }),
            'unemployment_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001',
                'min': '0',
                'max': '0.5'
            }),
            'housing_fund_rate': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0001',
                'min': '0',
                'max': '0.5'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        base_rate = cleaned_data.get('base_salary_rate')
        performance_rate = cleaned_data.get('performance_rate')
        allowance_rate = cleaned_data.get('allowance_rate')
        
        if base_rate and performance_rate and allowance_rate:
            total_rate = base_rate + performance_rate + allowance_rate
            if total_rate > 1:
                raise forms.ValidationError('基本工资、绩效工资和津贴比例之和不能超过100%！')
        
        return cleaned_data


class PayrollPeriodForm(forms.ModelForm):
    """工资周期表单"""
    
    class Meta:
        model = PayrollPeriod
        fields = ['name', 'year', 'month', 'start_date', 'end_date']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'year': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '2020',
                'max': '2050'
            }),
            'month': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '12'
            }),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            today = date.today()
            self.fields['year'].initial = today.year
            self.fields['month'].initial = today.month
            self.fields['name'].initial = f"{today.year}年{today.month}月工资"

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        year = cleaned_data.get('year')
        month = cleaned_data.get('month')
        
        if start_date and end_date:
            if start_date > end_date:
                raise forms.ValidationError('结束日期不能早于开始日期！')
        
        # 检查同年同月是否已存在
        if year and month:
            existing = PayrollPeriod.objects.filter(year=year, month=month)
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                raise forms.ValidationError(f'{year}年{month}月的工资周期已存在！')
        
        return cleaned_data


class SalaryRecordForm(forms.ModelForm):
    """薪资记录表单"""
    
    class Meta:
        model = SalaryRecord
        fields = [
            'employee', 'payroll_period', 'salary_structure', 
            'base_salary', 'performance_bonus', 'allowances', 
            'overtime_hours', 'overtime_pay', 'working_days',
            'leave_days', 'late_deduction', 'absent_deduction',
            'other_deductions', 'remarks'
        ]
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-control'}),
            'payroll_period': forms.Select(attrs={'class': 'form-control'}),
            'salary_structure': forms.Select(attrs={'class': 'form-control'}),
            'base_salary': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'performance_bonus': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'allowances': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'overtime_hours': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'min': '0'
            }),
            'overtime_pay': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'working_days': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'min': '0'
            }),
            'leave_days': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'min': '0'
            }),
            'late_deduction': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'absent_deduction': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'other_deductions': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['employee'].queryset = Employee.objects.filter(is_active=True)
        self.fields['payroll_period'].queryset = PayrollPeriod.objects.filter(is_closed=False)
        self.fields['salary_structure'].queryset = SalaryStructure.objects.filter(is_active=True)
        
        self.fields['employee'].empty_label = "选择员工"
        self.fields['payroll_period'].empty_label = "选择工资周期"
        self.fields['salary_structure'].empty_label = "选择薪资结构"


class SalaryAdjustmentForm(forms.ModelForm):
    """薪资调整表单"""
    
    class Meta:
        model = SalaryAdjustment
        fields = [
            'employee', 'adjustment_type', 'old_salary', 'new_salary',
            'effective_date', 'reason', 'approved_by'
        ]
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-control'}),
            'adjustment_type': forms.Select(attrs={'class': 'form-control'}),
            'old_salary': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'new_salary': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'effective_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '请详细说明调整原因'
            }),
            'approved_by': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['employee'].queryset = Employee.objects.filter(is_active=True)
        self.fields['approved_by'].queryset = Employee.objects.filter(is_active=True)
        
        self.fields['employee'].empty_label = "选择员工"
        self.fields['approved_by'].empty_label = "选择批准人"
        
        if not self.instance.pk:
            self.fields['effective_date'].initial = date.today()

    def clean(self):
        cleaned_data = super().clean()
        old_salary = cleaned_data.get('old_salary')
        new_salary = cleaned_data.get('new_salary')
        
        if old_salary and new_salary:
            if old_salary == new_salary:
                raise forms.ValidationError('新工资不能与原工资相同！')
        
        return cleaned_data


class SalarySearchForm(forms.Form):
    """薪资记录搜索表单"""
    employee = forms.ModelChoiceField(
        label='员工',
        queryset=Employee.objects.filter(is_active=True),
        required=False,
        empty_label="所有员工",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    payroll_period = forms.ModelChoiceField(
        label='工资周期',
        queryset=PayrollPeriod.objects.all().order_by('-year', '-month'),
        required=False,
        empty_label="所有周期",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    is_calculated = forms.ChoiceField(
        label='计算状态',
        choices=[('', '全部'), ('1', '已计算'), ('0', '未计算')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    is_paid = forms.ChoiceField(
        label='发放状态',
        choices=[('', '全部'), ('1', '已发放'), ('0', '未发放')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def clean_is_calculated(self):
        value = self.cleaned_data.get('is_calculated')
        if value == '1':
            return True
        elif value == '0':
            return False
        return None

    def clean_is_paid(self):
        value = self.cleaned_data.get('is_paid')
        if value == '1':
            return True
        elif value == '0':
            return False
        return None