from django.contrib import admin
from .models import Post, Comment, Topic, PostLike, CommentLike

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ['name', 'usage_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name']
    readonly_fields = ['usage_count', 'created_at']
    ordering = ['-usage_count']

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'preview_content', 'content_type', 'status', 'view_count', 'created_at']
    list_filter = ['content_type', 'status', 'author__school', 'created_at']
    search_fields = ['content', 'author__name']
    readonly_fields = ['view_count', 'like_count', 'comment_count', 'created_at', 'updated_at']
    list_select_related = ['author', 'reviewed_by']
    
    def preview_content(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    preview_content.short_description = '内容预览'

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'preview_content', 'post', 'like_count', 'created_at']
    list_filter = ['post__author__school', 'created_at']
    search_fields = ['content', 'author__name']
    readonly_fields = ['like_count', 'created_at', 'updated_at']
    list_select_related = ['author', 'post']
    
    def preview_content(self, obj):
        return obj.content[:30] + '...' if len(obj.content) > 30 else obj.content
    preview_content.short_description = '内容预览'

@admin.register(PostLike)
class PostLikeAdmin(admin.ModelAdmin):
    list_display = ['post', 'user', 'created_at']
    list_filter = ['created_at']
    list_select_related = ['post', 'user']

@admin.register(CommentLike)
class CommentLikeAdmin(admin.ModelAdmin):
    list_display = ['comment', 'user', 'created_at']
    list_filter = ['created_at']
    list_select_related = ['comment', 'user']
