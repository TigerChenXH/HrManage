"""
招聘管理模块的表单定义
"""

from django import forms
from django.utils import timezone
from datetime import date, time

from .models import JobPosition, Candidate, JobApplication, Interview, Offer
from employees.models import Employee
from departments.models import Department


class JobPositionForm(forms.ModelForm):
    """职位表单"""
    
    class Meta:
        model = JobPosition
        fields = [
            'title', 'code', 'department', 'hiring_manager',
            'description', 'requirements', 'responsibilities',
            'benefits', 'experience_required', 'education_required',
            'salary_min', 'salary_max', 'headcount', 'location',
            'job_type', 'priority', 'deadline'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-control'}),
            'hiring_manager': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '请详细描述职位信息'
            }),
            'requirements': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '请列出任职要求'
            }),
            'responsibilities': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '请描述工作职责'
            }),
            'benefits': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请描述福利待遇'
            }),
            'experience_required': forms.Select(attrs={'class': 'form-control'}),
            'education_required': forms.Select(attrs={'class': 'form-control'}),
            'salary_min': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '1000'
            }),
            'salary_max': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '1000'
            }),
            'headcount': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1'
            }),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'job_type': forms.TextInput(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'deadline': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].queryset = Department.objects.filter(is_active=True)
        self.fields['hiring_manager'].queryset = Employee.objects.filter(is_active=True)
        
        self.fields['department'].empty_label = "选择部门"
        self.fields['hiring_manager'].empty_label = "选择招聘负责人"

    def clean(self):
        cleaned_data = super().clean()
        salary_min = cleaned_data.get('salary_min')
        salary_max = cleaned_data.get('salary_max')
        
        if salary_min and salary_max:
            if salary_min > salary_max:
                raise forms.ValidationError('最低薪资不能高于最高薪资！')
        
        return cleaned_data


class CandidateForm(forms.ModelForm):
    """候选人表单"""
    
    class Meta:
        model = Candidate
        fields = [
            'name', 'gender', 'birth_date', 'phone', 'email',
            'education', 'school', 'major', 'experience_years',
            'current_company', 'current_position', 'expected_salary',
            'self_introduction', 'skills', 'address', 'resume_file'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'education': forms.TextInput(attrs={'class': 'form-control'}),
            'school': forms.TextInput(attrs={'class': 'form-control'}),
            'major': forms.TextInput(attrs={'class': 'form-control'}),
            'experience_years': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'current_company': forms.TextInput(attrs={'class': 'form-control'}),
            'current_position': forms.TextInput(attrs={'class': 'form-control'}),
            'expected_salary': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '1000'
            }),
            'self_introduction': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '请介绍一下您自己'
            }),
            'skills': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请列出您的技能特长'
            }),
            'address': forms.TextInput(attrs={'class': 'form-control'}),
            'resume_file': forms.FileInput(attrs={'class': 'form-control'}),
        }


class JobApplicationForm(forms.ModelForm):
    """求职申请表单"""
    
    class Meta:
        model = JobApplication
        fields = ['candidate', 'position', 'notes']
        widgets = {
            'candidate': forms.Select(attrs={'class': 'form-control'}),
            'position': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '备注信息'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['candidate'].queryset = Candidate.objects.all()
        self.fields['position'].queryset = JobPosition.objects.filter(status='PUBLISHED')
        
        self.fields['candidate'].empty_label = "选择候选人"
        self.fields['position'].empty_label = "选择职位"


class InterviewForm(forms.ModelForm):
    """面试表单"""
    
    class Meta:
        model = Interview
        fields = [
            'application', 'round_number', 'interview_type',
            'scheduled_date', 'scheduled_time', 'location',
            'interviewer', 'meeting_link'
        ]
        widgets = {
            'application': forms.Select(attrs={'class': 'form-control'}),
            'round_number': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1'
            }),
            'interview_type': forms.Select(attrs={'class': 'form-control'}),
            'scheduled_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'scheduled_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'interviewer': forms.Select(attrs={'class': 'form-control'}),
            'meeting_link': forms.URLInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['application'].queryset = JobApplication.objects.filter(
            status__in=['SUBMITTED', 'SCREENING', 'INTERVIEW_SCHEDULED']
        )
        self.fields['interviewer'].queryset = Employee.objects.filter(is_active=True)
        
        self.fields['application'].empty_label = "选择求职申请"
        self.fields['interviewer'].empty_label = "选择面试官"


class OfferForm(forms.ModelForm):
    """Offer表单"""
    
    class Meta:
        model = Offer
        fields = [
            'application', 'offered_salary', 'bonus_details',
            'benefits', 'start_date', 'probation_period',
            'expiry_date', 'notes'
        ]
        widgets = {
            'application': forms.Select(attrs={'class': 'form-control'}),
            'offered_salary': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '1000'
            }),
            'bonus_details': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请详细说明奖金构成'
            }),
            'benefits': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请详细说明福利待遇'
            }),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'probation_period': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'expiry_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '其他说明'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['application'].queryset = JobApplication.objects.filter(
            status='INTERVIEWED'
        )
        self.fields['application'].empty_label = "选择求职申请"


class JobSearchForm(forms.Form):
    """职位搜索表单"""
    title = forms.CharField(
        label='职位名称',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '输入职位名称'
        })
    )
    department = forms.ModelChoiceField(
        label='部门',
        queryset=Department.objects.filter(is_active=True),
        required=False,
        empty_label="所有部门",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    status = forms.ChoiceField(
        label='状态',
        choices=[('', '全部')] + JobPosition.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )


class CandidateSearchForm(forms.Form):
    """候选人搜索表单"""
    name = forms.CharField(
        label='姓名',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '输入候选人姓名'
        })
    )
    email = forms.CharField(
        label='邮箱',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '输入邮箱地址'
        })
    )
    education = forms.CharField(
        label='学历',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '输入学历'
        })
    )
    experience_years = forms.IntegerField(
        label='最少工作年限',
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '0',
            'placeholder': '输入年限'
        })
    )