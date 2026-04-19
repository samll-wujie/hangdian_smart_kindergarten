from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid

class Grade(models.Model):
    """
    年级模型 - 固定年级：托班、小班、中班、大班
    """
    GRADE_CHOICES = (
        ('nursery', '托班'),
        ('small', '小班'),
        ('middle', '中班'),
        ('large', '大班'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=20, choices=GRADE_CHOICES, unique=True, verbose_name='年级名称')
    display_name = models.CharField(max_length=20, verbose_name='显示名称')
    display_order = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(4)],
        unique=True,
        verbose_name='显示顺序'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        verbose_name = '年级'
        verbose_name_plural = verbose_name
        db_table = 'grades'
        ordering = ['display_order']
    
    def __str__(self):
        return self.display_name
    
    def save(self, *args, **kwargs):
        # 自动设置显示名称
        grade_display_map = {
            'nursery': '托班',
            'small': '小班', 
            'middle': '中班',
            'large': '大班'
        }
        self.display_name = grade_display_map.get(self.name, self.name)
        super().save(*args, **kwargs)

class Class(models.Model):
    """
    班级模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    class_name = models.CharField(max_length=50, verbose_name='班级名称')
    grade = models.ForeignKey(Grade, on_delete=models.CASCADE, related_name='classes', verbose_name='所属年级')
    school = models.ForeignKey('users.School', on_delete=models.CASCADE, related_name='classes', verbose_name='所属幼儿园')
    display_order = models.PositiveSmallIntegerField(default=1, verbose_name='显示顺序')
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '班级'
        verbose_name_plural = verbose_name
        db_table = 'classes'
        ordering = ['grade__display_order', 'display_order', 'class_name']
        unique_together = ['class_name', 'school']  # 同一幼儿园内班级名称唯一
    
    def __str__(self):
        return f"{self.class_name} ({self.grade.display_name})"
    
    @property
    def student_count(self):
        """获取班级学生数量"""
        return self.users.filter(user_type='parent', is_active=True).count()
    
    @property
    def teacher_count(self):
        """获取班级教师数量"""
        return self.users.filter(
            user_type='staff', 
            is_active=True,
            role__in=['head_teacher', 'assistant_teacher']
        ).count()

class ClassStudentRelation(models.Model):
    """
    班级学生关系模型（用于记录学生与班级的关系）
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    class_rel = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='student_relations', verbose_name='班级')
    student_user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='class_relations', verbose_name='学生用户')
    join_date = models.DateField(auto_now_add=True, verbose_name='加入日期')
    is_active = models.BooleanField(default=True, verbose_name='是否在班')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '班级学生关系'
        verbose_name_plural = verbose_name
        db_table = 'class_student_relations'
        unique_together = ['class_rel', 'student_user']
    
    def __str__(self):
        return f"{self.student_user.name} - {self.class_rel.class_name}"

