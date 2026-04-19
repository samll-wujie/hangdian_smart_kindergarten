from django.urls import path
from . import views

urlpatterns = [
    # 页面路由
    path('management/', views.lesson_plans_management_page, name='lesson_plans_management_page'),
    # 教学计划管理
    path('lesson/publish/', views.publish_lesson_plan, name='publish_lesson_plan'),
    path('lesson/update/', views.update_lesson_plan, name='update_lesson_plan'),
    path('lesson/current-week/', views.get_current_week_lesson_plan, name='get_current_week_lesson_plan'),
    path('lesson/week/', views.get_lesson_plan_by_week, name='get_lesson_plan_by_week'),
    path('lesson/mark-completed/', views.mark_lesson_completed, name='mark_lesson_completed'),
    
    # 教学计划模板
    path('lesson/template/create/', views.create_lesson_template, name='create_lesson_template'),
    path('lesson/templates/', views.get_lesson_templates, name='get_lesson_templates'),
    path('lesson/template/apply/', views.apply_lesson_template, name='apply_lesson_template'),
    
    # 教学分析
    path('lesson/teaching-summary/', views.get_teaching_summary, name='get_teaching_summary'),
]