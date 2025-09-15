"""
招聘管理数据模型
定义岗位、简历、面试等相关数据
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from departments.models import Department
from employees.models import Employee


class JobPosition(models.Model):
    """
    职位模型
    """
    STATUS_CHOICES = [
        ('DRAFT', '草稿'),
        ('PUBLISHED', '已发布'),
        ('CLOSED', '已关闭'),
        ('FILLED', '已招满'),
    ]
    
    EXPERIENCE_CHOICES = [
        ('0', '不限'),
        ('1', '1年以下'),
        ('1-3', '1-3年'),
        ('3-5', '3-5年'),
        ('5-10', '5-10年'),
        ('10+', '10年以上'),
    ]
    
    EDUCATION_CHOICES = [
        ('HIGH_SCHOOL', '高中'),
        ('COLLEGE', '大专'),
        ('BACHELOR', '本科'),
        ('MASTER', '硕士'),
        ('DOCTOR', '博士'),
        ('UNLIMITED', '不限'),
    ]

    title = models.CharField('职位名称', max_length=100)
    code = models.CharField('职位编码', max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE,
                                  verbose_name='招聘部门')
    hiring_manager = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                      verbose_name='招聘负责人',
                                      related_name='managed_positions')
    
    # 职位信息
    description = models.TextField('职位描述')
    requirements = models.TextField('任职要求')
    responsibilities = models.TextField('工作职责')
    benefits = models.TextField('福利待遇', blank=True)
    
    # 招聘要求
    experience_required = models.CharField('工作经验', max_length=10,
                                          choices=EXPERIENCE_CHOICES, default='0')
    education_required = models.CharField('学历要求', max_length=20,
                                         choices=EDUCATION_CHOICES, default='BACHELOR')
    salary_min = models.DecimalField('最低薪资', max_digits=10, decimal_places=2,
                                    null=True, blank=True)
    salary_max = models.DecimalField('最高薪资', max_digits=10, decimal_places=2,
                                    null=True, blank=True)
    
    # 招聘信息
    headcount = models.IntegerField('招聘人数', validators=[MinValueValidator(1)], default=1)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    publish_date = models.DateTimeField('发布时间', null=True, blank=True)
    deadline = models.DateField('截止日期', null=True, blank=True)
    
    # 其他信息
    location = models.CharField('工作地点', max_length=100, blank=True)
    job_type = models.CharField('工作类型', max_length=50, default='全职')
    priority = models.CharField('招聘优先级', max_length=20,
                               choices=[('LOW', '低'), ('NORMAL', '正常'), ('HIGH', '高'), ('URGENT', '紧急')],
                               default='NORMAL')
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '职位'
        verbose_name_plural = '职位'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.department.name})"

    def get_application_count(self):
        """获取申请人数"""
        return self.applications.count()

    def get_interview_count(self):
        """获取面试人数"""
        return self.applications.filter(status__in=['INTERVIEW_SCHEDULED', 'INTERVIEWED']).count()


class Candidate(models.Model):
    """
    候选人模型
    """
    GENDER_CHOICES = [
        ('M', '男'),
        ('F', '女'),
        ('O', '其他'),
    ]

    name = models.CharField('姓名', max_length=50)
    email = models.EmailField('邮箱', unique=True)
    phone = models.CharField('手机号码', max_length=15)
    gender = models.CharField('性别', max_length=1, choices=GENDER_CHOICES, blank=True)
    birth_date = models.DateField('出生日期', null=True, blank=True)
    education = models.CharField('学历', max_length=20, blank=True)
    school = models.CharField('毕业院校', max_length=100, blank=True)
    major = models.CharField('专业', max_length=100, blank=True)
    experience_years = models.IntegerField('工作年限', default=0)
    current_company = models.CharField('当前公司', max_length=100, blank=True)
    current_position = models.CharField('当前职位', max_length=100, blank=True)
    expected_salary = models.DecimalField('期望薪资', max_digits=10, decimal_places=2,
                                         null=True, blank=True)
    resume_file = models.FileField('简历文件', upload_to='resumes/', null=True, blank=True)
    self_introduction = models.TextField('自我介绍', blank=True)
    skills = models.TextField('技能特长', blank=True)
    address = models.CharField('居住地址', max_length=200, blank=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '候选人'
        verbose_name_plural = '候选人'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.email})"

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


class JobApplication(models.Model):
    """
    求职申请模型
    """
    STATUS_CHOICES = [
        ('SUBMITTED', '已提交'),
        ('SCREENING', '简历筛选中'),
        ('INTERVIEW_SCHEDULED', '面试安排'),
        ('INTERVIEWED', '已面试'),
        ('OFFER_SENT', '已发送Offer'),
        ('HIRED', '已录用'),
        ('REJECTED', '已拒绝'),
        ('WITHDRAWN', '已撤回'),
    ]

    position = models.ForeignKey(JobPosition, on_delete=models.CASCADE,
                                verbose_name='申请职位', related_name='applications')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE,
                                 verbose_name='候选人', related_name='applications')
    status = models.CharField('申请状态', max_length=20, choices=STATUS_CHOICES, default='SUBMITTED')
    applied_date = models.DateTimeField('申请时间', auto_now_add=True)
    
    # 筛选信息
    screener = models.ForeignKey(Employee, on_delete=models.SET_NULL,
                                null=True, blank=True,
                                verbose_name='筛选人',
                                related_name='screened_applications')
    screening_date = models.DateTimeField('筛选时间', null=True, blank=True)
    screening_notes = models.TextField('筛选备注', blank=True)
    
    # 评分
    resume_score = models.IntegerField('简历评分', validators=[MinValueValidator(1), MaxValueValidator(10)],
                                      null=True, blank=True)
    interview_score = models.IntegerField('面试评分', validators=[MinValueValidator(1), MaxValueValidator(10)],
                                         null=True, blank=True)
    overall_score = models.IntegerField('综合评分', validators=[MinValueValidator(1), MaxValueValidator(10)],
                                       null=True, blank=True)
    
    # 其他信息
    notes = models.TextField('备注', blank=True)
    rejection_reason = models.TextField('拒绝原因', blank=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '求职申请'
        verbose_name_plural = '求职申请'
        unique_together = ['position', 'candidate']
        ordering = ['-applied_date']

    def __str__(self):
        return f"{self.candidate.name} - {self.position.title}"


class Interview(models.Model):
    """
    面试模型
    """
    INTERVIEW_TYPES = [
        ('PHONE', '电话面试'),
        ('VIDEO', '视频面试'),
        ('ONSITE', '现场面试'),
        ('ONLINE', '在线笔试'),
    ]
    
    STATUS_CHOICES = [
        ('SCHEDULED', '已安排'),
        ('CONFIRMED', '已确认'),
        ('COMPLETED', '已完成'),
        ('CANCELLED', '已取消'),
        ('NO_SHOW', '未出席'),
    ]

    application = models.ForeignKey(JobApplication, on_delete=models.CASCADE,
                                   verbose_name='求职申请', related_name='interviews')
    interview_type = models.CharField('面试类型', max_length=20, choices=INTERVIEW_TYPES)
    round_number = models.IntegerField('面试轮次', default=1)
    
    # 时间安排
    scheduled_date = models.DateField('面试日期')
    scheduled_time = models.TimeField('面试时间')
    duration = models.IntegerField('面试时长(分钟)', default=60)
    
    # 面试官
    interviewer = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                   verbose_name='主面试官', related_name='conducted_interviews')
    additional_interviewers = models.ManyToManyField(Employee, blank=True,
                                                    verbose_name='其他面试官',
                                                    related_name='participated_interviews')
    
    # 地点信息
    location = models.CharField('面试地点', max_length=200, blank=True)
    meeting_link = models.URLField('会议链接', blank=True)
    
    # 状态和结果
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='SCHEDULED')
    feedback = models.TextField('面试反馈', blank=True)
    technical_score = models.IntegerField('技术评分', validators=[MinValueValidator(1), MaxValueValidator(10)],
                                         null=True, blank=True)
    communication_score = models.IntegerField('沟通能力评分', validators=[MinValueValidator(1), MaxValueValidator(10)],
                                             null=True, blank=True)
    cultural_fit_score = models.IntegerField('文化匹配评分', validators=[MinValueValidator(1), MaxValueValidator(10)],
                                            null=True, blank=True)
    overall_impression = models.CharField('整体印象', max_length=20,
                                         choices=[('POOR', '差'), ('FAIR', '一般'), ('GOOD', '好'), ('EXCELLENT', '优秀')],
                                         blank=True)
    recommendation = models.CharField('推荐决定', max_length=20,
                                     choices=[('HIRE', '录用'), ('REJECT', '拒绝'), ('PENDING', '待定')],
                                     blank=True)
    
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '面试'
        verbose_name_plural = '面试'
        ordering = ['-scheduled_date', '-scheduled_time']

    def __str__(self):
        return f"{self.application.candidate.name} - {self.application.position.title} - 第{self.round_number}轮"


class Offer(models.Model):
    """
    Offer模型
    """
    STATUS_CHOICES = [
        ('PREPARED', '准备中'),
        ('SENT', '已发送'),
        ('ACCEPTED', '已接受'),
        ('DECLINED', '已拒绝'),
        ('EXPIRED', '已过期'),
        ('WITHDRAWN', '已撤回'),
    ]

    application = models.OneToOneField(JobApplication, on_delete=models.CASCADE,
                                      verbose_name='求职申请', related_name='offer')
    
    # Offer详情
    offered_salary = models.DecimalField('提供薪资', max_digits=10, decimal_places=2)
    bonus_details = models.TextField('奖金说明', blank=True)
    benefits = models.TextField('福利待遇', blank=True)
    start_date = models.DateField('预计入职日期')
    probation_period = models.IntegerField('试用期(月)', default=3)
    
    # 状态信息
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='PREPARED')
    sent_date = models.DateTimeField('发送时间', null=True, blank=True)
    expiry_date = models.DateField('过期日期', null=True, blank=True)
    response_date = models.DateTimeField('回复时间', null=True, blank=True)
    
    # 准备和发送人
    prepared_by = models.ForeignKey(Employee, on_delete=models.CASCADE,
                                   verbose_name='准备人', related_name='prepared_offers')
    approved_by = models.ForeignKey(Employee, on_delete=models.SET_NULL,
                                   null=True, blank=True,
                                   verbose_name='批准人', related_name='approved_offers')
    
    notes = models.TextField('备注', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = 'Offer'
        verbose_name_plural = 'Offer'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.application.candidate.name} - {self.application.position.title} - Offer"