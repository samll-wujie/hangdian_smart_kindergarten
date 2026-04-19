from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import RegexValidator
import uuid

# 用户数据模型（User、School等）

class UserManager(BaseUserManager):
    def create_user(self, phone, password=None, **extra_fields):
        if not phone:
            raise ValueError('手机号是必填项')
        
        user = self.model(phone=phone, **extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(phone, password, **extra_fields)

class School(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name='幼儿园名称')
    address = models.TextField(verbose_name='幼儿园地址')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '幼儿园'
        verbose_name_plural = verbose_name
        db_table = 'schools'

    def __str__(self):
        return self.name

class User(AbstractBaseUser, PermissionsMixin):
    # 用户类型
    USER_TYPE_CHOICES = (
        ('staff', '教职工'),
        ('parent', '家长'),
    )
    
    # 教职工角色
    STAFF_ROLE_CHOICES = (
        ('principal', '园长'),
        ('head_teacher', '主教师'),
        ('assistant_teacher', '副教师'),
    )
    
    # 家长角色
    PARENT_ROLE_CHOICES = (
        ('mother', '妈妈'),
        ('father', '爸爸'),
        ('grandpa', '爷爷'),
        ('grandma', '奶奶'),
        ('grandpa_m', '姥爷'),
        ('grandma_m', '姥姥'),
        ('brother', '哥哥'),
        ('sister', '姐姐'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # 基础信息
    phone_regex = RegexValidator(regex=r'^1[3-9]\d{9}$', message="手机号格式不正确")
    phone = models.CharField(validators=[phone_regex], max_length=20, unique=True, verbose_name='手机号')
    name = models.CharField(max_length=100, verbose_name='姓名')
    avatar_url = models.URLField(max_length=500, blank=True, null=True, verbose_name='头像URL')
    
    # 角色和类型
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, verbose_name='用户类型')
    role = models.CharField(max_length=20, verbose_name='角色')
    
    # 关联信息
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='users', verbose_name='所属幼儿园')
    class_rel = models.ForeignKey('classes.Class', on_delete=models.SET_NULL, null=True, blank=True, 
                                 verbose_name='关联班级')
    
    # 家长特有信息
    child_name = models.CharField(max_length=100, blank=True, null=True, verbose_name='幼儿姓名')
    
    # 系统字段
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    is_staff = models.BooleanField(default=False, verbose_name='是否管理员')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    objects = UserManager()

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = ['name']

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = verbose_name
        db_table = 'users'
        indexes = [
            models.Index(fields=['phone']),
            models.Index(fields=['user_type']),
            models.Index(fields=['school']),
        ]

    def __str__(self):
        return f"{self.name} ({self.phone})"

    def get_role_display_name(self):
        """获取角色显示名称"""
        if self.user_type == 'staff':
            for role_value, role_name in self.STAFF_ROLE_CHOICES:
                if role_value == self.role:
                    return role_name
        else:
            for role_value, role_name in self.PARENT_ROLE_CHOICES:
                if role_value == self.role:
                    return role_name
        return self.role

    @property
    def class_name(self):
        """获取班级名称"""
        return self.class_rel.class_name if self.class_rel else ''

