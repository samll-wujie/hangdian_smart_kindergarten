from django.urls import path, include
from apps.users.views import register_page, login_page, user_management_page  

urlpatterns = [
    # 页面路由
    path('register/', register_page, name='register'),
    path('login/', login_page, name='login'),
    path('users/management/', user_management_page, name='user_management'),
    
    # API路由
    path('api/web/', include([
        path('users/', include('apps.users.urls')),
        path('posts/', include('apps.posts.urls')),
        path('food/', include('apps.food.urls')),
        path('lesson/', include('apps.lessons.urls')),
        path('classes/', include('apps.classes.urls')),
    ])),
    # 直接映射旧API路径到正确的视图函数
    from apps.posts.views import get_post_list
    path('api/web/post/list/', get_post_list, name='get_post_list_legacy'),
]