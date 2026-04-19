from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid
from datetime import date, timedelta

class LessonPlan(models.Model):
    """
    教学计划模型
    """
    WEEKDAY_CHOICES = (
        ('monday', '周一'),
        ('tuesday', '周二'),
        ('wednesday', '周三'),
        ('thursday', '周四'),
        ('friday', '周五'),
        ('saturday', '周六'),
        ('sunday', '周日'),
    )
    
    COURSE_TYPE_CHOICES = (
        ('language', '语言'),
        ('math', '数学'),
        ('science', '科学'),
        ('art', '艺术'),
        ('music', '音乐'),
        ('sports', '体育'),
        ('life', '生活'),
        ('other', '其他'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # 基本信息
    course_name = models.CharField(max_length=100, verbose_name='课程名称')
    course_type = models.CharField(max_length=20, choices=COURSE_TYPE_CHOICES, verbose_name='课程类型')
    description = models.TextField(blank=True, verbose_name='课程描述')
    objectives = models.TextField(blank=True, verbose_name='教学目标')
    materials = models.TextField(blank=True, verbose_name='教学材料')
    
    # 时间安排
    weekday = models.CharField(max_length=10, choices=WEEKDAY_CHOICES, verbose_name='星期')
    start_time = models.TimeField(verbose_name='开始时间')
    end_time = models.TimeField(verbose_name='结束时间')
    duration_minutes = models.PositiveIntegerField(
        validators=[MinValueValidator(5), MaxValueValidator(480)],
        verbose_name='课时(分钟)'
    )
    
    # 关联信息
    school = models.ForeignKey('users.School', on_delete=models.CASCADE, related_name='lesson_plans', verbose_name='所属幼儿园')
    grade = models.ForeignKey('classes.Grade', on_delete=models.CASCADE, verbose_name='适用年级')
    class_rel = models.ForeignKey('classes.Class', on_delete=models.CASCADE, null=True, blank=True, verbose_name='适用班级')
    teacher = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='taught_lessons', verbose_name='授课教师')

    # 周计划信息
    week_start_date = models.DateField(verbose_name='周开始日期')
    week_end_date = models.DateField(verbose_name='周结束日期')
    week_number = models.PositiveIntegerField(verbose_name='周次')
    
    # 教学状态
    is_completed = models.BooleanField(default=False, verbose_name='是否完成')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')
    completion_notes = models.TextField(blank=True, verbose_name='完成情况记录')
    
    # 系统字段
    created_by = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='created_lesson_plans', verbose_name='创建者')
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '教学计划'
        verbose_name_plural = verbose_name
        db_table = 'lesson_plans'
        ordering = ['week_start_date', 'weekday', 'start_time']
        indexes = [
            models.Index(fields=['week_start_date', 'school']),
            models.Index(fields=['school', 'week_start_date']),
            models.Index(fields=['grade', 'week_start_date']),
            models.Index(fields=['teacher', 'week_start_date']),
        ]
        unique_together = ['week_start_date', 'weekday', 'start_time', 'grade', 'class_rel', 'course_name']
    
    def __str__(self):
        return f"{self.week_start_date}周 - {self.get_weekday_display()} - {self.course_name}"
    
    def save(self, *args, **kwargs):
        # 自动计算周结束日期和课时
        if self.week_start_date and not self.week_end_date:
            self.week_end_date = self.week_start_date + timedelta(days=6)
        
        if self.start_time and self.end_time:
            start_dt = timedelta(hours=self.start_time.hour, minutes=self.start_time.minute)
            end_dt = timedelta(hours=self.end_time.hour, minutes=self.end_time.minute)
            self.duration_minutes = int((end_dt - start_dt).total_seconds() / 60)
        
        # 计算周次（基于学年开始，假设9月1日为学年开始）
        if self.week_start_date:
            year_start = date(self.week_start_date.year, 9, 1)
            if self.week_start_date.month < 9:  # 如果是上半年，学年开始是去年9月
                year_start = date(self.week_start_date.year - 1, 9, 1)
            
            days_diff = (self.week_start_date - year_start).days
            self.week_number = max(1, (days_diff // 7) + 1)
        
        super().save(*args, **kwargs)

class LessonPlanImage(models.Model):
    """
    教学计划图片模型（存储生成的教学计划图片）
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    week_start_date = models.DateField(verbose_name='周开始日期')
    school = models.ForeignKey('users.School', on_delete=models.CASCADE, related_name='lesson_plan_images', verbose_name='所属幼儿园')
    grade = models.ForeignKey('classes.Grade', on_delete=models.CASCADE, verbose_name='适用年级')
    
    # 图片信息
    image_url = models.URLField(max_length=500, verbose_name='图片URL')
    image_width = models.PositiveIntegerField(default=800, verbose_name='图片宽度')
    image_height = models.PositiveIntegerField(default=1000, verbose_name='图片高度')
    
    # 发布信息
    published_by = models.ForeignKey('users.User', on_delete=models.CASCADE, verbose_name='发布者')
    is_published = models.BooleanField(default=False, verbose_name='是否已发布')
    published_at = models.DateTimeField(null=True, blank=True, verbose_name='发布时间')

    # 系统字段
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '教学计划图片'
        verbose_name_plural = verbose_name
        db_table = 'lesson_plan_images'
        ordering = ['-week_start_date']
        unique_together = ['week_start_date', 'school', 'grade']
    
    def __str__(self):
        return f"{self.week_start_date}周教学计划图片 - {self.grade.name}"

class LessonTemplate(models.Model):
    """
    教学计划模板模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, verbose_name='模板名称')
    description = models.TextField(blank=True, verbose_name='模板描述')
    
    # 模板内容
    template_data = models.JSONField(verbose_name='模板数据')
    
    # 关联信息
    school = models.ForeignKey('users.School', on_delete=models.CASCADE, related_name='lesson_templates', verbose_name='所属幼儿园')
    grade = models.ForeignKey('classes.Grade', on_delete=models.CASCADE, verbose_name='适用年级')
    created_by = models.ForeignKey('users.User', on_delete=models.CASCADE, verbose_name='创建者')
    
    # 系统字段
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    usage_count = models.PositiveIntegerField(default=0, verbose_name='使用次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '教学计划模板'
        verbose_name_plural = verbose_name
        db_table = 'lesson_templates'
        ordering = ['-usage_count', '-created_at']
    
    def __str__(self):
        return self.name
    
class LessonAttendance(models.Model):
    """
    课程考勤模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson_plan = models.ForeignKey(LessonPlan, on_delete=models.CASCADE, related_name='attendances', verbose_name='教学计划')
    student = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='lesson_attendances', verbose_name='学生')
    
    # 考勤状态
    attendance_status = models.CharField(max_length=10, choices=(
        ('present', '出席'),
        ('absent', '缺席'),
        ('late', '迟到'),
        ('leave', '请假'),
    ), verbose_name='考勤状态')
    
    # 考勤记录
    check_in_time = models.DateTimeField(null=True, blank=True, verbose_name='签到时间')
    check_out_time = models.DateTimeField(null=True, blank=True, verbose_name='签退时间')
    notes = models.TextField(blank=True, verbose_name='考勤备注')
    
    # 系统字段
    recorded_by = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='recorded_attendances', verbose_name='记录人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '课程考勤'
        verbose_name_plural = verbose_name
        db_table = 'lesson_attendances'
        unique_together = ['lesson_plan', 'student']
    
    def __str__(self):
        return f"{self.student.name} - {self.lesson_plan.course_name}"
    
class LessonEvaluation(models.Model):
    """
    教学评价模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson_plan = models.ForeignKey(LessonPlan, on_delete=models.CASCADE, related_name='evaluations', verbose_name='教学计划')
    
    # 评价内容
    evaluation_text = models.TextField(verbose_name='评价内容')
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='评分(1-5)'
    )
    
    # 评价维度
    preparation_score = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='备课准备'
    )
    implementation_score = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='实施效果'
    )
    student_engagement_score = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='学生参与'
    )
    
    # 评价人
    evaluator = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='lesson_evaluations', verbose_name='评价人')
    evaluation_date = models.DateField(auto_now_add=True, verbose_name='评价日期')
    
    # 系统字段
    is_active = models.BooleanField(default=True, verbose_name='是否有效')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '教学评价'
        verbose_name_plural = verbose_name
        db_table = 'lesson_evaluations'
        ordering = ['-evaluation_date']
    
    def __str__(self):
        return f"{self.lesson_plan.course_name} - 评价"