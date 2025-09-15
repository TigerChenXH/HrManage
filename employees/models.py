"""
员工信息管理数据模型
定义员工的详细信息，包括基本信息、联系方式、工作信息等
"""

from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from departments.models import Department


class Employee(models.Model):
    """
    员工模型
    扩展Django User模型，包含详细的员工信息
    """
    GENDER_CHOICES = [
        ('M', '男'),
        ('F', '女'),
        ('O', '其他'),
    ]
    
    MARITAL_STATUS_CHOICES = [
        ('SINGLE', '未婚'),
        ('MARRIED', '已婚'),
        ('DIVORCED', '离异'),
        ('WIDOWED', '丧偶'),
    ]
    
    EDUCATION_CHOICES = [
        ('HIGH_SCHOOL', '高中'),
        ('COLLEGE', '大专'),
        ('BACHELOR', '本科'),
        ('MASTER', '硕士'),
        ('DOCTOR', '博士'),
        ('OTHER', '其他'),
    ]

    # 关联Django用户模型
    user = models.OneToOneField(User, on_delete=models.CASCADE, 
                               verbose_name='用户账号')
    
    # 基本信息
    employee_id = models.CharField('工号', max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE,
                                  verbose_name='所属部门')
    position = models.CharField('职位', max_length=100)
    level = models.CharField('职级', max_length=50, blank=True)
    manager = models.ForeignKey('self', on_delete=models.SET_NULL,
                               null=True, blank=True,
                               verbose_name='直属上级',
                               related_name='subordinates')
    
    # 个人信息
    gender = models.CharField('性别', max_length=1, choices=GENDER_CHOICES)
    birth_date = models.DateField('出生日期', null=True, blank=True)
    id_card = models.CharField('身份证号', max_length=18, unique=True)
    phone = models.CharField('手机号码', max_length=15)
    personal_email = models.EmailField('个人邮箱', blank=True)
    address = models.CharField('家庭住址', max_length=200, blank=True)
    emergency_contact = models.CharField('紧急联系人', max_length=50, blank=True)
    emergency_phone = models.CharField('紧急联系电话', max_length=15, blank=True)
    
    # 教育和工作信息
    education = models.CharField('学历', max_length=20, 
                                choices=EDUCATION_CHOICES, default='BACHELOR')
    school = models.CharField('毕业院校', max_length=100, blank=True)
    major = models.CharField('专业', max_length=100, blank=True)
    marital_status = models.CharField('婚姻状况', max_length=10,
                                     choices=MARITAL_STATUS_CHOICES,
                                     default='SINGLE')
    
    # 工作信息
    hire_date = models.DateField('入职日期')
    probation_end_date = models.DateField('试用期结束日期', null=True, blank=True)
    contract_start_date = models.DateField('合同开始日期', null=True, blank=True)
    contract_end_date = models.DateField('合同结束日期', null=True, blank=True)
    base_salary = models.DecimalField('基本工资', max_digits=10, decimal_places=2,
                                     default=0)
    allowance = models.DecimalField('津贴补助', max_digits=10, decimal_places=2,
                                   default=0, blank=True)
    bonus = models.DecimalField('奖金', max_digits=10, decimal_places=2,
                               default=0, blank=True)
    
    # 状态信息
    is_active = models.BooleanField('在职状态', default=True)
    leave_date = models.DateField('离职日期', null=True, blank=True)
    leave_reason = models.TextField('离职原因', blank=True)
    
    # 附加信息
    avatar = models.ImageField('头像', upload_to='avatars/', null=True, blank=True)
    bio = models.TextField('个人简介', blank=True)
    skills = models.TextField('技能特长', blank=True)
    remarks = models.TextField('备注', blank=True)
    
    # 系统字段
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '员工'
        verbose_name_plural = '员工'
        ordering = ['employee_id']

    def __str__(self):
        return f"{self.employee_id} - {self.user.get_full_name()}"

    def get_absolute_url(self):
        """获取员工详情页面URL"""
        return reverse('employees:detail', kwargs={'pk': self.pk})

    @property
    def full_name(self):
        """获取员工全名"""
        return self.user.get_full_name() or self.user.username

    @property
    def age(self):
        """计算年龄"""
        if self.birth_date:
            from datetime import date
            today = date.today()
            return today.year - self.birth_date.year - (
                (today.month, today.day) < (self.birth_date.month, self.birth_date.day)
            )
        return None

    @property
    def work_years(self):
        """计算工作年限"""
        from datetime import date
        today = date.today()
        return today.year - self.hire_date.year

    def get_subordinate_count(self):
        """获取下属员工数量"""
        return self.subordinates.filter(is_active=True).count()

    def is_manager(self):
        """判断是否为管理者"""
        return self.subordinates.filter(is_active=True).exists() or \
               self.managed_departments.filter(is_active=True).exists()

    def get_attendance_summary(self, year=None, month=None):
        """获取考勤汇总信息"""
        from attendance.models import AttendanceRecord
        from datetime import date
        
        if year is None:
            year = date.today().year
        if month is None:
            month = date.today().month
            
        records = AttendanceRecord.objects.filter(
            employee=self,
            date__year=year,
            date__month=month
        )
        
        return {
            'total_days': records.count(),
            'present_days': records.filter(status='PRESENT').count(),
            'late_days': records.filter(is_late=True).count(),
            'early_leave_days': records.filter(is_early_leave=True).count(),
            'absent_days': records.filter(status='ABSENT').count(),
        }


class EmployeeDocument(models.Model):
    """
    员工文档模型
    存储员工相关的文档资料
    """
    DOCUMENT_TYPES = [
        ('RESUME', '简历'),
        ('CONTRACT', '劳动合同'),
        ('ID_CARD', '身份证'),
        ('DIPLOMA', '学历证书'),
        ('CERTIFICATE', '资格证书'),
        ('PHOTO', '证件照'),
        ('OTHER', '其他'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                related_name='documents',
                                verbose_name='员工')
    document_type = models.CharField('文档类型', max_length=20,
                                   choices=DOCUMENT_TYPES)
    name = models.CharField('文档名称', max_length=100)
    file = models.FileField('文件', upload_to='employee_documents/')
    description = models.TextField('描述', blank=True)
    uploaded_at = models.DateTimeField('上传时间', auto_now_add=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE,
                                   verbose_name='上传者')

    class Meta:
        verbose_name = '员工文档'
        verbose_name_plural = '员工文档'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.employee.full_name} - {self.name}"