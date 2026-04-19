from django.urls import path
from . import views

urlpatterns = [
    # 食谱管理
    path('food/publish/', views.publish_food_menu, name='publish_food_menu'),
    path('food/update/', views.update_food_menu, name='update_food_menu'),
    path('food/today/', views.get_today_food_menu, name='get_today_food_menu'),
    path('food/date/', views.get_food_menu_by_date, name='get_food_menu_by_date'),
    path('food/week/', views.get_food_menu_week, name='get_food_menu_week'),
    
    # 食谱模板
    path('food/template/create/', views.create_food_template, name='create_food_template'),
    path('food/templates/', views.get_food_templates, name='get_food_templates'),
    path('food/template/apply/', views.apply_food_template, name='apply_food_template'),
    
    # 营养分析
    path('food/nutrition/summary/', views.get_nutrition_summary, name='get_nutrition_summary'),
]