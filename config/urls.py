from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API接口
    path('api/web/', include('apps.users.urls')),
    path('api/web/', include('apps.classes.urls')),
    path('api/web/', include('apps.posts.urls')),
    path('api/web/', include('apps.food.urls')),
    path('api/web/', include('apps.lessons.urls')),
    
    # Web页面路由
    path('', TemplateView.as_view(template_name='dashboard.html'), name='home'),
    path('dashboard/', TemplateView.as_view(template_name='dashboard.html'), name='dashboard'),
    path('login/', TemplateView.as_view(template_name='auth/login.html'), name='login'),
    path('register/', TemplateView.as_view(template_name='auth/register.html'), name='register'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    
    path('users/', TemplateView.as_view(template_name='users/management.html'), name='user_management'),
    path('users/management/', TemplateView.as_view(template_name='users/management.html'), name='user_management_alias'),
    path('classes/', TemplateView.as_view(template_name='classes/management.html'), name='class_management'),
    path('posts/', TemplateView.as_view(template_name='posts/management.html'), name='post_management'),
    path('food/', TemplateView.as_view(template_name='food/management.html'), name='food_management'),
    path('lessons/', TemplateView.as_view(template_name='lessons/management.html'), name='lesson_management'),
    path('comments/', TemplateView.as_view(template_name='comments/management.html'), name='comment_management'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)