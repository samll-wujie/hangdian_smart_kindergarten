from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid
from datetime import date

class FoodMenu(models.Model):
    """
    食谱模型
    """
    MEAL_TYPE_CHOICES = (
        ('breakfast', '早餐'),
        ('morning_snack', '早点'),
        ('lunch', '午餐'),
        ('afternoon_snack', '午点'),
        ('dinner', '晚餐'),
    )
    
    NUTRITION_CATEGORY_CHOICES = (
        ('staple', '主食'),
        ('meat', '肉类'),
        ('vegetable', '蔬菜'),
        ('fruit', '水果'),
        ('dairy', '奶制品'),
        ('other', '其他'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # 基本信息
    menu_date = models.DateField(verbose_name='食谱日期')
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES, verbose_name='餐次类型')
    food_name = models.CharField(max_length=100, verbose_name='食物名称')
    nutrition_category = models.CharField(max_length=20, choices=NUTRITION_CATEGORY_CHOICES, verbose_name='营养分类')
    description = models.TextField(blank=True, verbose_name='食物描述')
    
    # 营养信息（可选）
    calories = models.FloatField(null=True, blank=True, verbose_name='热量(kcal)')
    protein = models.FloatField(null=True, blank=True, verbose_name='蛋白质(g)')
    fat = models.FloatField(null=True, blank=True, verbose_name='脂肪(g)')
    carbohydrate = models.FloatField(null=True, blank=True, verbose_name='碳水化合物(g)')
    
    # 份量信息
    portion_size = models.CharField(max_length=50, blank=True, verbose_name='份量')
    
    # 关联信息
    school = models.ForeignKey('users.School', on_delete=models.CASCADE, related_name='food_menus', verbose_name='所属幼儿园')
    grade = models.ForeignKey('classes.Grade', on_delete=models.CASCADE, null=True, blank=True, verbose_name='适用年级')
    class_rel = models.ForeignKey('classes.Class', on_delete=models.CASCADE, null=True, blank=True, verbose_name='适用班级')

    # 系统字段
    created_by = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='created_food_menus', verbose_name='创建者')
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '食谱'
        verbose_name_plural = verbose_name
        db_table = 'food_menus'
        ordering = ['menu_date', 'meal_type']
        indexes = [
            models.Index(fields=['menu_date', 'school']),
            models.Index(fields=['school', 'menu_date']),
            models.Index(fields=['meal_type', 'menu_date']),
        ]
        unique_together = ['menu_date', 'meal_type', 'food_name', 'school']
    
    def __str__(self):
        return f"{self.menu_date} - {self.get_meal_type_display()} - {self.food_name}"

class FoodMenuImage(models.Model):
    """
    食谱图片模型（存储生成的食谱图片）
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    menu_date = models.DateField(unique=True, verbose_name='食谱日期')
    school = models.ForeignKey('users.School', on_delete=models.CASCADE, related_name='food_menu_images', verbose_name='所属幼儿园')
    
    # 图片信息
    image_url = models.URLField(max_length=500, verbose_name='图片URL')
    image_width = models.PositiveIntegerField(default=800, verbose_name='图片宽度')
    image_height = models.PositiveIntegerField(default=600, verbose_name='图片高度')
    
    # 发布信息
    published_by = models.ForeignKey('users.User', on_delete=models.CASCADE, verbose_name='发布者')
    is_published = models.BooleanField(default=False, verbose_name='是否已发布')
    published_at = models.DateTimeField(null=True, blank=True, verbose_name='发布时间')
    
    # 系统字段
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '食谱图片'
        verbose_name_plural = verbose_name
        db_table = 'food_menu_images'
        ordering = ['-menu_date']
        unique_together = ['menu_date', 'school']
    
    def __str__(self):
        return f"{self.menu_date}食谱图片"

class FoodTemplate(models.Model):
    """
    食谱模板模型（用于快速创建食谱）
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, verbose_name='模板名称')
    description = models.TextField(blank=True, verbose_name='模板描述')
    
    # 模板内容
    template_data = models.JSONField(verbose_name='模板数据')
    
    # 关联信息
    school = models.ForeignKey('users.School', on_delete=models.CASCADE, related_name='food_templates', verbose_name='所属幼儿园')
    created_by = models.ForeignKey('users.User', on_delete=models.CASCADE, verbose_name='创建者')
    
    # 系统字段
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    usage_count = models.PositiveIntegerField(default=0, verbose_name='使用次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '食谱模板'
        verbose_name_plural = verbose_name
        db_table = 'food_templates'
        ordering = ['-usage_count', '-created_at']
    
    def __str__(self):
        return self.name
    
class FoodAllergyInfo(models.Model):
    """
    食物过敏信息模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    food_name = models.CharField(max_length=100, verbose_name='食物名称')
    allergy_type = models.CharField(max_length=100, verbose_name='过敏类型')
    description = models.TextField(verbose_name='过敏描述')
    severity = models.CharField(max_length=20, choices=(
        ('mild', '轻微'),
        ('moderate', '中度'),
        ('severe', '严重'),
    ), verbose_name='严重程度')
    
    # 关联信息
    school = models.ForeignKey('users.School', on_delete=models.CASCADE, related_name='food_allergies', verbose_name='所属幼儿园')
    
    # 系统字段
    is_active = models.BooleanField(default=True, verbose_name='是否有效')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '食物过敏信息'
        verbose_name_plural = verbose_name
        db_table = 'food_allergy_info'
        ordering = ['food_name', 'allergy_type']
    
    def __str__(self):
        return f"{self.food_name} - {self.allergy_type}"