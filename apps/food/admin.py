from django.contrib import admin
from .models import FoodMenu, FoodMenuImage, FoodTemplate, FoodAllergyInfo

@admin.register(FoodMenu)
class FoodMenuAdmin(admin.ModelAdmin):
    list_display = ['menu_date', 'meal_type', 'food_name', 'nutrition_category', 'school', 'created_by']
    list_filter = ['menu_date', 'meal_type', 'nutrition_category', 'school', 'created_at']
    search_fields = ['food_name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    list_select_related = ['school', 'created_by', 'grade', 'class_rel']
    date_hierarchy = 'menu_date'

@admin.register(FoodMenuImage)
class FoodMenuImageAdmin(admin.ModelAdmin):
    list_display = ['menu_date', 'school', 'is_published', 'published_at']
    list_filter = ['menu_date', 'school', 'is_published', 'published_at']
    readonly_fields = ['created_at', 'updated_at']
    list_select_related = ['school', 'published_by']

@admin.register(FoodTemplate)
class FoodTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'school', 'created_by', 'usage_count', 'created_at']
    list_filter = ['school', 'created_by', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['usage_count', 'created_at', 'updated_at']
    list_select_related = ['school', 'created_by']

@admin.register(FoodAllergyInfo)
class FoodAllergyInfoAdmin(admin.ModelAdmin):
    list_display = ['food_name', 'allergy_type', 'severity', 'school']
    list_filter = ['allergy_type', 'severity', 'school', 'created_at']
    search_fields = ['food_name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    list_select_related = ['school']