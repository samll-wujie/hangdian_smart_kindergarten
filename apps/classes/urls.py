from django.urls import path
from . import views

urlpatterns = [
    # 年级相关
    path('grades/', views.get_grades, name='get_grades'),
    
    # 班级管理
    path('class/create/', views.create_class, name='create_class'),
    path('class/update/', views.update_class, name='update_class'),
    path('class/delete/', views.delete_class, name='delete_class'),
    path('class/list/', views.get_class_list, name='get_class_list'),
    path('class/detail/<uuid:class_id>/', views.get_class_detail, name='get_class_detail'),
    
    # 班级学生管理
    path('class/<uuid:class_id>/students/', views.get_class_students, name='get_class_students'),
    path('class/student/add/', views.add_student_to_class, name='add_student_to_class'),
]