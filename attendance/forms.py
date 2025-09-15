"""
考勤管理的表单定义
"""

from django import forms
from django.utils import timezone
from datetime import date, time
from .models import AttendanceRecord, LeaveRequest, LeaveType, OvertimeRecord
from employees.models import Employee


class AttendanceRecordForm(forms.ModelForm):
    """考勤记录表单"""
    
    class Meta:
        model = AttendanceRecord
        fields = ['employee', 'date', 'check_in_time', 'check_out_time', 
                 'status', 'remarks']
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'check_in_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'check_out_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请输入备注信息'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['employee'].queryset = Employee.objects.filter(is_active=True)
        self.fields['employee'].empty_label = "选择员工"
        
        # 默认日期为今天
        if not self.instance.pk:
            self.fields['date'].initial = date.today()


class CheckInForm(forms.Form):
    """签到表单"""
    check_in_time = forms.TimeField(
        label='签到时间',
        initial=timezone.now().time(),
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time'
        })
    )
    remarks = forms.CharField(
        label='备注',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': '可选的备注信息'
        })
    )


class CheckOutForm(forms.Form):
    """签退表单"""
    check_out_time = forms.TimeField(
        label='签退时间',
        initial=timezone.now().time(),
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time'
        })
    )
    remarks = forms.CharField(
        label='备注',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': '可选的备注信息'
        })
    )


class LeaveRequestForm(forms.ModelForm):
    """请假申请表单"""
    
    class Meta:
        model = LeaveRequest
        fields = ['leave_type', 'start_date', 'end_date', 'reason']
        widgets = {
            'leave_type': forms.Select(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '请详细说明请假原因'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['leave_type'].queryset = LeaveType.objects.filter(is_active=True)
        self.fields['leave_type'].empty_label = "选择请假类型"
        
        # 默认开始日期为明天
        if not self.instance.pk:
            from datetime import timedelta
            tomorrow = date.today() + timedelta(days=1)
            self.fields['start_date'].initial = tomorrow
            self.fields['end_date'].initial = tomorrow

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        
        if start_date and end_date:
            if start_date > end_date:
                raise forms.ValidationError('结束日期不能早于开始日期！')
            
            if start_date < date.today():
                raise forms.ValidationError('开始日期不能早于今天！')
        
        return cleaned_data


class LeaveApprovalForm(forms.ModelForm):
    """请假审批表单"""
    
    class Meta:
        model = LeaveRequest
        fields = ['status', 'approval_comment']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'approval_comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请输入审批意见'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 只显示审批相关的状态选项
        self.fields['status'].choices = [
            ('APPROVED', '批准'),
            ('REJECTED', '拒绝'),
        ]


class OvertimeRequestForm(forms.ModelForm):
    """加班申请表单"""
    
    class Meta:
        model = OvertimeRecord
        fields = ['date', 'start_time', 'end_time', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'start_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'end_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '请详细说明加班原因'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 默认日期为今天
        if not self.instance.pk:
            self.fields['date'].initial = date.today()

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        date_value = cleaned_data.get('date')
        
        if date_value and date_value > date.today():
            raise forms.ValidationError('加班日期不能是未来日期！')
        
        if start_time and end_time:
            # 计算加班时长
            from datetime import datetime, timedelta
            start_datetime = datetime.combine(date.today(), start_time)
            end_datetime = datetime.combine(date.today(), end_time)
            
            # 如果结束时间早于开始时间，假设跨天
            if end_datetime <= start_datetime:
                end_datetime += timedelta(days=1)
            
            hours = (end_datetime - start_datetime).total_seconds() / 3600
            if hours <= 0:
                raise forms.ValidationError('加班结束时间必须晚于开始时间！')
            
            # 将计算的小时数存储在cleaned_data中
            cleaned_data['hours'] = round(hours, 2)
        
        return cleaned_data


class OvertimeApprovalForm(forms.ModelForm):
    """加班审批表单"""
    
    class Meta:
        model = OvertimeRecord
        fields = ['status', 'approval_comment']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'approval_comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '请输入审批意见'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 只显示审批相关的状态选项
        self.fields['status'].choices = [
            ('APPROVED', '批准'),
            ('REJECTED', '拒绝'),
        ]


class AttendanceSearchForm(forms.Form):
    """考勤搜索表单"""
    employee = forms.ModelChoiceField(
        label='员工',
        queryset=Employee.objects.filter(is_active=True),
        required=False,
        empty_label="所有员工",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    start_date = forms.DateField(
        label='开始日期',
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    end_date = forms.DateField(
        label='结束日期',
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    status = forms.ChoiceField(
        label='考勤状态',
        choices=[('', '全部')] + AttendanceRecord.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 默认查询本月数据
        if not self.is_bound:
            today = date.today()
            self.fields['start_date'].initial = date(today.year, today.month, 1)
            self.fields['end_date'].initial = today