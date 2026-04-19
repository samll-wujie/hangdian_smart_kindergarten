from rest_framework import serializers
from .models import FoodMenu, FoodMenuImage, FoodTemplate, FoodAllergyInfo
from datetime import date

class FoodMenuItemSerializer(serializers.Serializer):
    """食谱项序列化器"""
    meal_type = serializers.ChoiceField(choices=FoodMenu.MEAL_TYPE_CHOICES, required=True)
    food_name = serializers.CharField(max_length=100, required=True)
    nutrition_category = serializers.ChoiceField(choices=FoodMenu.NUTRITION_CATEGORY_CHOICES, required=True)
    description = serializers.CharField(required=False, allow_blank=True)
    portion_size = serializers.CharField(max_length=50, required=False, allow_blank=True)
    
    # 营养信息（可选）
    calories = serializers.FloatField(required=False, allow_null=True)
    protein = serializers.FloatField(required=False, allow_null=True)
    fat = serializers.FloatField(required=False, allow_null=True)
    carbohydrate = serializers.FloatField(required=False, allow_null=True)

class FoodMenuCreateSerializer(serializers.Serializer):
    """创建食谱序列化器"""
    menu_date = serializers.DateField(required=True)
    food_items = serializers.ListField(
        child=FoodMenuItemSerializer(),
        required=True,
        min_length=1
    )
    grade = serializers.CharField(required=False, allow_null=True)
    class_rel = serializers.CharField(required=False, allow_null=True)
    
    def validate_menu_date(self, value):
        if value < date.today():
            raise serializers.ValidationError("不能创建过去日期的食谱")
        return value
    
    def validate_food_items(self, value):
        # 检查每个餐次类型是否唯一
        meal_types = [item.get('meal_type') for item in value]
        if len(meal_types) != len(set(meal_types)):
            raise serializers.ValidationError("餐次类型不能重复")
        return value

class FoodMenuUpdateSerializer(serializers.Serializer):
    """修改食谱序列化器"""
    menu_date = serializers.DateField(required=True)
    food_items = serializers.ListField(
        child=FoodMenuItemSerializer(),
        required=True,
        min_length=1
    )
    
    def validate_menu_date(self, value):
        if value < date.today():
            raise serializers.ValidationError("不能修改为过去日期的食谱")
        return value

class FoodMenuImageSerializer(serializers.ModelSerializer):
    """食谱图片序列化器"""
    class Meta:
        model = FoodMenuImage
        fields = ['id', 'menu_date', 'image_url', 'image_width', 'image_height', 
                 'is_published', 'published_at', 'created_at']
        read_only_fields = ['id', 'created_at']

class FoodMenuDetailSerializer(serializers.ModelSerializer):
    """食谱详情序列化器"""
    meal_type_display = serializers.CharField(source='get_meal_type_display', read_only=True)
    nutrition_category_display = serializers.CharField(source='get_nutrition_category_display', read_only=True)
    grade_name = serializers.CharField(source='grade.display_name', read_only=True, allow_null=True)
    class_name = serializers.CharField(source='class_rel.class_name', read_only=True, allow_null=True)
    
    class Meta:
        model = FoodMenu
        fields = [
            'id', 'menu_date', 'meal_type', 'meal_type_display', 'food_name',
            'nutrition_category', 'nutrition_category_display', 'description',
            'calories', 'protein', 'fat', 'carbohydrate', 'portion_size',
            'grade', 'grade_name', 'class_rel', 'class_name', 'created_at'
        ]

class DailyFoodMenuSerializer(serializers.Serializer):
    """每日食谱序列化器"""
    menu_date = serializers.DateField()
    breakfast = serializers.ListField(child=FoodMenuDetailSerializer(), required=False)
    morning_snack = serializers.ListField(child=FoodMenuDetailSerializer(), required=False)
    lunch = serializers.ListField(child=FoodMenuDetailSerializer(), required=False)
    afternoon_snack = serializers.ListField(child=FoodMenuDetailSerializer(), required=False)
    dinner = serializers.ListField(child=FoodMenuDetailSerializer(), required=False)
    
    def to_representation(self, instance):
        """将食谱按餐次类型分组"""
        representation = {
            'menu_date': instance['menu_date'],
            'breakfast': [],
            'morning_snack': [],
            'lunch': [],
            'afternoon_snack': [],
            'dinner': []
        }
        
        for food_menu in instance['food_menus']:
            meal_type = food_menu.meal_type
            if meal_type in representation:
                representation[meal_type].append(FoodMenuDetailSerializer(food_menu).data)
        
        return representation

class FoodTemplateSerializer(serializers.ModelSerializer):
    """食谱模板序列化器"""
    created_by_name = serializers.CharField(source='created_by.name', read_only=True)
    
    class Meta:
        model = FoodTemplate
        fields = [
            'id', 'name', 'description', 'template_data', 'created_by', 
            'created_by_name', 'usage_count', 'created_at'
        ]
        read_only_fields = ['id', 'created_by', 'usage_count', 'created_at']

class FoodAllergyInfoSerializer(serializers.ModelSerializer):
    """食物过敏信息序列化器"""
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    
    class Meta:
        model = FoodAllergyInfo
        fields = [
            'id', 'food_name', 'allergy_type', 'description', 'severity', 
            'severity_display', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class NutritionSummarySerializer(serializers.Serializer):
    """营养汇总序列化器"""
    menu_date = serializers.DateField()
    total_calories = serializers.FloatField()
    total_protein = serializers.FloatField()
    total_fat = serializers.FloatField()
    total_carbohydrate = serializers.FloatField()
    meal_count = serializers.IntegerField()
    food_variety = serializers.IntegerField()
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        
        # 添加营养评价
        calories = representation['total_calories']
        if calories < 800:
            representation['calories_evaluation'] = '偏低'
        elif calories > 1200:
            representation['calories_evaluation'] = '偏高'
        else:
            representation['calories_evaluation'] = '适中'
        
        return representation