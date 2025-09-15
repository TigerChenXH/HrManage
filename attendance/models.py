"""
考勤管理数据模型
定义考勤记录、请假、加班等相关数据结构
"""

from django.db import models
from django.utils import timezone
from datetime import datetime, time, timedelta
from employees.models import Employee


class AttendanceRule(models.Model):
    """
    考勤规则模型
    定义考勤的基本规则，如上下班时间、迟到早退标准等
    """
    name = models.CharField('规则名称', max_length=100)
    work_start_time = models.TimeField('上班时间', default=time(9, 0))
    work_end_time = models.TimeField('下班时间', default=time(18, 0))
    break_start_time = models.TimeField('午休开始时间', default=time(12, 0))
    break_end_time = models.TimeField('午休结束时间', default=time(13, 0))
    late_threshold = models.IntegerField('迟到阈值(分钟)', default=10)
    early_leave_threshold = models.IntegerField('早退阈值(分钟)', default=10)
    is_default = models.BooleanField('默认规则', default=False)
    is_active = models.BooleanField('启用状态', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '考勤规则'
        verbose_name_plural = '考勤规则'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.is_default:
            # 确保只有一个默认规则
            AttendanceRule.objects.filter(is_default=True).update(is_default=False)
        super().save(*args, **kwargs)


class AttendanceRecord(models.Model):
    """
    考勤记录模型
    记录员工的日常考勤信息
    """
    STATUS_CHOICES = [
        ('PRESENT', '正常出勤'),
        ('LATE', '迟到'),
        ('EARLY_LEAVE', '早退'),
        ('ABSENT', '缺勤'),
        ('LEAVE', '请假'),
        ('OVERTIME', '加班'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                verbose_name='员工', related_name='attendance_records')
    date = models.DateField('日期')
    check_in_time = models.TimeField('签到时间', null=True, blank=True)
    check_out_time = models.TimeField('签退时间', null=True, blank=True)
    status = models.CharField('考勤状态', max_length=20, choices=STATUS_CHOICES,
                             default='PRESENT')
    is_late = models.BooleanField('是否迟到', default=False)
    is_early_leave = models.BooleanField('是否早退', default=False)
    late_minutes = models.IntegerField('迟到分钟数', default=0)
    early_leave_minutes = models.IntegerField('早退分钟数', default=0)
    work_hours = models.DecimalField('工作时长(小时)', max_digits=4, decimal_places=2,
                                   default=0)
    overtime_hours = models.DecimalField('加班时长(小时)', max_digits=4, decimal_places=2,
                                       default=0)
    remarks = models.TextField('备注', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '考勤记录'
        verbose_name_plural = '考勤记录'
        unique_together = ['employee', 'date']
        ordering = ['-date', 'employee__employee_id']

    def __str__(self):
        return f"{self.employee.full_name} - {self.date}"

    def calculate_work_hours(self):
        """计算工作时长"""
        if self.check_in_time and self.check_out_time:
            # 获取考勤规则
            rule = AttendanceRule.objects.filter(is_default=True).first()
            if not rule:
                rule = AttendanceRule.objects.filter(is_active=True).first()
            
            if rule:
                # 计算工作时间（扣除午休时间）
                work_start = datetime.combine(self.date, self.check_in_time)
                work_end = datetime.combine(self.date, self.check_out_time)
                
                # 如果跨越了午休时间，需要扣除
                break_start = datetime.combine(self.date, rule.break_start_time)
                break_end = datetime.combine(self.date, rule.break_end_time)
                
                total_minutes = (work_end - work_start).total_seconds() / 60
                
                # 检查是否跨越午休时间
                if work_start < break_end and work_end > break_start:
                    break_minutes = (break_end - break_start).total_seconds() / 60
                    total_minutes -= break_minutes
                
                self.work_hours = max(0, total_minutes / 60)
                
                # 计算加班时间
                standard_end = datetime.combine(self.date, rule.work_end_time)
                if work_end > standard_end:
                    overtime_minutes = (work_end - standard_end).total_seconds() / 60
                    self.overtime_hours = overtime_minutes / 60
                else:
                    self.overtime_hours = 0

    def check_late_and_early_leave(self):
        """检查迟到和早退"""
        rule = AttendanceRule.objects.filter(is_default=True).first()
        if not rule:
            rule = AttendanceRule.objects.filter(is_active=True).first()
        
        if rule:
            # 检查迟到
            if self.check_in_time:
                standard_start = datetime.combine(self.date, rule.work_start_time)
                actual_start = datetime.combine(self.date, self.check_in_time)
                
                if actual_start > standard_start:
                    late_delta = actual_start - standard_start
                    self.late_minutes = late_delta.total_seconds() / 60
                    self.is_late = self.late_minutes > rule.late_threshold
                
            # 检查早退
            if self.check_out_time:
                standard_end = datetime.combine(self.date, rule.work_end_time)
                actual_end = datetime.combine(self.date, self.check_out_time)
                
                if actual_end < standard_end:
                    early_delta = standard_end - actual_end
                    self.early_leave_minutes = early_delta.total_seconds() / 60
                    self.is_early_leave = self.early_leave_minutes > rule.early_leave_threshold

    def save(self, *args, **kwargs):
        """保存时自动计算相关数据"""
        self.check_late_and_early_leave()
        self.calculate_work_hours()
        super().save(*args, **kwargs)


class LeaveType(models.Model):
    """
    请假类型模型
    """
    name = models.CharField('请假类型', max_length=50, unique=True)
    code = models.CharField('类型代码', max_length=20, unique=True)
    days_per_year = models.IntegerField('年度可请天数', default=0,
                                       help_text='0表示无限制')
    requires_approval = models.BooleanField('需要审批', default=True)
    is_paid = models.BooleanField('是否带薪', default=False)
    description = models.TextField('描述', blank=True)
    is_active = models.BooleanField('启用状态', default=True)

    class Meta:
        verbose_name = '请假类型'
        verbose_name_plural = '请假类型'

    def __str__(self):
        return self.name


class LeaveRequest(models.Model):
    """
    请假申请模型
    """
    STATUS_CHOICES = [
        ('PENDING', '待审批'),
        ('APPROVED', '已批准'),
        ('REJECTED', '已拒绝'),
        ('CANCELLED', '已取消'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                verbose_name='申请人', related_name='leave_requests')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE,
                                  verbose_name='请假类型')
    start_date = models.DateField('开始日期')
    end_date = models.DateField('结束日期')
    days = models.DecimalField('请假天数', max_digits=4, decimal_places=1)
    reason = models.TextField('请假原因')
    status = models.CharField('审批状态', max_length=20, choices=STATUS_CHOICES,
                             default='PENDING')
    approver = models.ForeignKey(Employee, on_delete=models.SET_NULL,
                                null=True, blank=True,
                                verbose_name='审批人',
                                related_name='approved_leaves')
    approval_time = models.DateTimeField('审批时间', null=True, blank=True)
    approval_comment = models.TextField('审批意见', blank=True)
    created_at = models.DateTimeField('申请时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '请假申请'
        verbose_name_plural = '请假申请'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.full_name} - {self.leave_type.name} - {self.start_date}"

    def calculate_days(self):
        """计算请假天数"""
        delta = self.end_date - self.start_date
        self.days = delta.days + 1

    def save(self, *args, **kwargs):
        self.calculate_days()
        super().save(*args, **kwargs)


class OvertimeRecord(models.Model):
    """
    加班记录模型
    """
    STATUS_CHOICES = [
        ('PENDING', '待审批'),
        ('APPROVED', '已批准'),
        ('REJECTED', '已拒绝'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                verbose_name='员工', related_name='overtime_records')
    date = models.DateField('加班日期')
    start_time = models.TimeField('开始时间')
    end_time = models.TimeField('结束时间')
    hours = models.DecimalField('加班时长(小时)', max_digits=4, decimal_places=2)
    reason = models.TextField('加班原因')
    status = models.CharField('审批状态', max_length=20, choices=STATUS_CHOICES,
                             default='PENDING')
    approver = models.ForeignKey(Employee, on_delete=models.SET_NULL,
                                null=True, blank=True,
                                verbose_name='审批人',
                                related_name='approved_overtimes')
    approval_time = models.DateTimeField('审批时间', null=True, blank=True)
    approval_comment = models.TextField('审批意见', blank=True)
    created_at = models.DateTimeField('申请时间', auto_now_add=True)

    class Meta:
        verbose_name = '加班记录'
        verbose_name_plural = '加班记录'
        ordering = ['-date']

    def __str__(self):
        return f"{self.employee.full_name} - {self.date} - {self.hours}小时"

    def calculate_hours(self):
        """计算加班时长"""
        start_datetime = datetime.combine(self.date, self.start_time)
        end_datetime = datetime.combine(self.date, self.end_time)
        
        # 如果结束时间小于开始时间，说明跨天了
        if self.end_time < self.start_time:
            end_datetime += timedelta(days=1)
        
        delta = end_datetime - start_datetime
        self.hours = delta.total_seconds() / 3600

    def save(self, *args, **kwargs):
        self.calculate_hours()
        super().save(*args, **kwargs)