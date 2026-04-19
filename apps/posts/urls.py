from django.urls import path
from . import views

urlpatterns = [
    # 页面路由
    path('', views.post_page, name='post_page'),
    path('management/', views.posts_management_page, name='posts_management_page'),
    # 动态管理
    path('post/create/', views.create_post, name='create_post'),
    path('post/update/', views.update_post, name='update_post'),
    path('post/delete/', views.delete_post, name='delete_post'),
    path('post/review/', views.review_post, name='review_post'),
    path('post/list/', views.get_post_list, name='get_post_list'),
    path('post/detail/<uuid:post_id>/', views.get_post_detail, name='get_post_detail'),
    path('post/<uuid:post_id>/comments/', views.get_post_comments, name='get_post_comments'),
    path('post/like/', views.like_post, name='like_post'),
    
    # 评论管理
    path('comment/create/', views.create_comment, name='create_comment'),
    path('comment/delete/', views.delete_comment, name='delete_comment'),
    
    # 话题管理
    path('topic/<str:topic_name>/posts/', views.get_topic_posts, name='get_topic_posts'),
]