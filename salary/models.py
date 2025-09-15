"""
薪资管理数据模型
定义薪资结构、工资条、个税等相关数据
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from employees.models import Employee


class SalaryStructure(models.Model):
    """
    薪资结构模型
    定义不同职位的薪资组成
    """
    name = models.CharField('薪资结构名称', max_length=100, unique=True)
    code = models.CharField('结构代码', max_length=20, unique=True)
    base_salary_rate = models.DecimalField('基本工资比例', max_digits=5, decimal_places=4,
                                          default=0.7, validators=[MinValueValidator(0), MaxValueValidator(1)])
    performance_rate = models.DecimalField('绩效工资比例', max_digits=5, decimal_places=4,
                                          default=0.2, validators=[MinValueValidator(0), MaxValueValidator(1)])
    allowance_rate = models.DecimalField('津贴补助比例', max_digits=5, decimal_places=4,
                                        default=0.1, validators=[MinValueValidator(0), MaxValueValidator(1)])
    overtime_hourly_rate = models.DecimalField('加班时薪倍率', max_digits=4, decimal_places=2,
                                              default=1.5, validators=[MinValueValidator(1)])
    
    # 社保公积金比例
    pension_rate = models.DecimalField('养老保险比例', max_digits=5, decimal_places=4,
                                      default=0.08, validators=[MinValueValidator(0), MaxValueValidator(0.5)])
    medical_rate = models.DecimalField('医疗保险比例', max_digits=5, decimal_places=4,
                                      default=0.02, validators=[MinValueValidator(0), MaxValueValidator(0.5)])
    unemployment_rate = models.DecimalField('失业保险比例', max_digits=5, decimal_places=4,
                                           default=0.005, validators=[MinValueValidator(0), MaxValueValidator(0.5)])
    housing_fund_rate = models.DecimalField('住房公积金比例', max_digits=5, decimal_places=4,
                                           default=0.12, validators=[MinValueValidator(0), MaxValueValidator(0.5)])
    
    description = models.TextField('描述', blank=True)
    is_active = models.BooleanField('启用状态', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '薪资结构'
        verbose_name_plural = '薪资结构'

    def __str__(self):
        return self.name


class PayrollPeriod(models.Model):
    """
    工资发放周期模型
    """
    name = models.CharField('周期名称', max_length=50)
    year = models.IntegerField('年份')
    month = models.IntegerField('月份', validators=[MinValueValidator(1), MaxValueValidator(12)])
    start_date = models.DateField('开始日期')
    end_date = models.DateField('结束日期')
    is_closed = models.BooleanField('是否已关闭', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '工资周期'
        verbose_name_plural = '工资周期'
        unique_together = ['year', 'month']
        ordering = ['-year', '-month']

    def __str__(self):
        return f"{self.year}年{self.month}月工资"


class SalaryRecord(models.Model):
    """
    工资记录模型
    记录员工的详细工资信息
    """
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                verbose_name='员工', related_name='salary_records')
    payroll_period = models.ForeignKey(PayrollPeriod, on_delete=models.CASCADE,
                                      verbose_name='工资周期', related_name='salary_records')
    salary_structure = models.ForeignKey(SalaryStructure, on_delete=models.CASCADE,
                                        verbose_name='薪资结构')
    
    # 基础信息
    base_salary = models.DecimalField('基本工资', max_digits=10, decimal_places=2, default=0)
    performance_bonus = models.DecimalField('绩效奖金', max_digits=10, decimal_places=2, default=0)
    allowances = models.DecimalField('津贴补助', max_digits=10, decimal_places=2, default=0)
    overtime_pay = models.DecimalField('加班费', max_digits=10, decimal_places=2, default=0)
    
    # 工时信息
    working_days = models.DecimalField('工作天数', max_digits=4, decimal_places=1, default=0)
    overtime_hours = models.DecimalField('加班小时', max_digits=6, decimal_places=2, default=0)
    leave_days = models.DecimalField('请假天数', max_digits=4, decimal_places=1, default=0)
    
    # 扣除项
    late_deduction = models.DecimalField('迟到扣款', max_digits=8, decimal_places=2, default=0)
    absent_deduction = models.DecimalField('缺勤扣款', max_digits=8, decimal_places=2, default=0)
    other_deductions = models.DecimalField('其他扣款', max_digits=8, decimal_places=2, default=0)
    
    # 社保公积金
    pension_insurance = models.DecimalField('养老保险', max_digits=8, decimal_places=2, default=0)
    medical_insurance = models.DecimalField('医疗保险', max_digits=8, decimal_places=2, default=0)
    unemployment_insurance = models.DecimalField('失业保险', max_digits=8, decimal_places=2, default=0)
    housing_fund = models.DecimalField('住房公积金', max_digits=8, decimal_places=2, default=0)
    
    # 计算结果
    gross_salary = models.DecimalField('应发工资', max_digits=10, decimal_places=2, default=0)
    total_deductions = models.DecimalField('总扣除', max_digits=10, decimal_places=2, default=0)
    taxable_income = models.DecimalField('应税收入', max_digits=10, decimal_places=2, default=0)
    income_tax = models.DecimalField('个人所得税', max_digits=8, decimal_places=2, default=0)
    net_salary = models.DecimalField('实发工资', max_digits=10, decimal_places=2, default=0)
    
    # 状态信息
    is_calculated = models.BooleanField('是否已计算', default=False)
    is_paid = models.BooleanField('是否已发放', default=False)
    paid_date = models.DateTimeField('发放时间', null=True, blank=True)
    remarks = models.TextField('备注', blank=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '工资记录'
        verbose_name_plural = '工资记录'
        unique_together = ['employee', 'payroll_period']
        ordering = ['-payroll_period__year', '-payroll_period__month', 'employee__employee_id']

    def __str__(self):
        return f"{self.employee.full_name} - {self.payroll_period}"

    def calculate_salary(self):
        """计算工资"""
        # 计算应发工资
        self.gross_salary = (
            self.base_salary + 
            self.performance_bonus + 
            self.allowances + 
            self.overtime_pay
        )
        
        # 计算社保公积金
        if self.salary_structure:
            base_for_insurance = self.base_salary
            self.pension_insurance = base_for_insurance * self.salary_structure.pension_rate
            self.medical_insurance = base_for_insurance * self.salary_structure.medical_rate
            self.unemployment_insurance = base_for_insurance * self.salary_structure.unemployment_rate
            self.housing_fund = base_for_insurance * self.salary_structure.housing_fund_rate
        
        # 计算总扣除
        self.total_deductions = (
            self.late_deduction +
            self.absent_deduction +
            self.other_deductions +
            self.pension_insurance +
            self.medical_insurance +
            self.unemployment_insurance +
            self.housing_fund
        )
        
        # 计算应税收入
        self.taxable_income = self.gross_salary - (
            self.pension_insurance +
            self.medical_insurance +
            self.unemployment_insurance +
            self.housing_fund
        )
        
        # 计算个人所得税
        self.income_tax = self.calculate_income_tax(self.taxable_income)
        
        # 计算实发工资
        self.net_salary = self.gross_salary - self.total_deductions - self.income_tax
        
        self.is_calculated = True

    def calculate_income_tax(self, taxable_income):
        """
        计算个人所得税（2021年税率表）
        """
        if taxable_income <= 5000:
            return Decimal('0')
        
        # 扣除起征点
        taxable = taxable_income - 5000
        
        # 税率表
        if taxable <= 3000:
            return taxable * Decimal('0.03')
        elif taxable <= 12000:
            return taxable * Decimal('0.10') - Decimal('210')
        elif taxable <= 25000:
            return taxable * Decimal('0.20') - Decimal('1410')
        elif taxable <= 35000:
            return taxable * Decimal('0.25') - Decimal('2660')
        elif taxable <= 55000:
            return taxable * Decimal('0.30') - Decimal('4410')
        elif taxable <= 80000:
            return taxable * Decimal('0.35') - Decimal('7160')
        else:
            return taxable * Decimal('0.45') - Decimal('15160')

    def save(self, *args, **kwargs):
        """保存时自动计算工资"""
        if self.base_salary and not self.is_calculated:
            self.calculate_salary()
        super().save(*args, **kwargs)


class SalaryAdjustment(models.Model):
    """
    薪资调整记录模型
    """
    ADJUSTMENT_TYPES = [
        ('PROMOTION', '晋升调薪'),
        ('ANNUAL', '年度调薪'),
        ('PERFORMANCE', '绩效调薪'),
        ('COST_LIVING', '生活成本调整'),
        ('OTHER', '其他'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                verbose_name='员工', related_name='salary_adjustments')
    adjustment_type = models.CharField('调整类型', max_length=20, choices=ADJUSTMENT_TYPES)
    old_salary = models.DecimalField('原工资', max_digits=10, decimal_places=2)
    new_salary = models.DecimalField('新工资', max_digits=10, decimal_places=2)
    adjustment_amount = models.DecimalField('调整金额', max_digits=10, decimal_places=2)
    adjustment_percentage = models.DecimalField('调整比例(%)', max_digits=5, decimal_places=2)
    effective_date = models.DateField('生效日期')
    reason = models.TextField('调整原因')
    approved_by = models.ForeignKey(Employee, on_delete=models.SET_NULL,
                                   null=True, blank=True,
                                   verbose_name='批准人',
                                   related_name='approved_adjustments')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '薪资调整'
        verbose_name_plural = '薪资调整'
        ordering = ['-effective_date']

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_adjustment_type_display()}"

    def save(self, *args, **kwargs):
        """保存时自动计算调整金额和比例"""
        self.adjustment_amount = self.new_salary - self.old_salary
        if self.old_salary > 0:
            self.adjustment_percentage = (self.adjustment_amount / self.old_salary) * 100
        super().save(*args, **kwargs)