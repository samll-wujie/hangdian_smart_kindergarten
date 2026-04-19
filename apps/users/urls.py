from django.urls import path
from . import views

urlpatterns = [
    # 认证相关
    path('user/register/', views.web_register, name='web_register'),
    path('user/login/', views.web_login, name='web_login'),
    path('user/logout/', views.web_logout, name='web_logout'),
    path('user/profile/', views.get_user_profile, name='get_user_profile'),
    
    # 用户管理
    path('user/list/', views.get_user_list, name='get_user_list'),
    path('user/create/', views.create_user, name='create_user'),
    path('user/update/', views.update_user, name='update_user'),
    path('user/delete/', views.delete_user, name='delete_user'),
]