from rest_framework import serializers
from .models import Post, Comment, Topic, PostLike, CommentLike
from apps.users.serializers import UserProfileSerializer

class TopicSerializer(serializers.ModelSerializer):
    """话题序列化器"""
    class Meta:
        model = Topic
        fields = ['id', 'name', 'usage_count', 'created_at']
        read_only_fields = ['id', 'usage_count', 'created_at']

from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os
import uuid

class PostCreateSerializer(serializers.Serializer):
    """创建动态序列化器"""
    content = serializers.CharField(
        max_length=100, 
        required=True, 
        error_messages={'max_length': '内容描述不能超过100个字'}
    )
    images = serializers.ListField(
        child=serializers.FileField(required=False),
        required=False,
        max_length=9,
        error_messages={'max_length': '最多只能上传9张图片'}
    )
    video = serializers.FileField(required=False, allow_null=True)
    topics = serializers.ListField(
        child=serializers.CharField(max_length=50),
        required=False
    )
    
    def validate_content(self, value):
        if len(value.strip()) == 0:
            raise serializers.ValidationError("内容描述不能为空")
        return value.strip()
    
    def validate_images(self, value):
        if value and len(value) > 9:
            raise serializers.ValidationError("最多只能上传9张图片")
        return value
    
    def validate(self, data):
        images = data.get('images', [])
        video = data.get('video')
        
        # 验证图片和视频不能同时存在
        if images and video:
            raise serializers.ValidationError("不能同时上传图片和视频")
        
        return data
    
    def save(self, **kwargs):
        """保存动态，处理文件上传"""
        content = self.validated_data['content']
        images = self.validated_data.get('images', [])
        video = self.validated_data.get('video')
        topics = self.validated_data.get('topics', [])
        author = kwargs.get('author')
        
        # 处理图片上传
        image_urls = []
        for image in images:
            # 生成唯一文件名
            filename = f"posts/{str(uuid.uuid4())}_{image.name}"
            # 保存文件
            filepath = default_storage.save(filename, ContentFile(image.read()))
            # 获取文件URL
            image_urls.append(default_storage.url(filepath))
        
        # 处理视频上传
        video_url = None
        if video:
            # 生成唯一文件名
            filename = f"posts/{str(uuid.uuid4())}_{video.name}"
            # 保存文件
            filepath = default_storage.save(filename, ContentFile(video.read()))
            # 获取文件URL
            video_url = default_storage.url(filepath)
        
        return {
            'content': content,
            'images': image_urls,
            'video_url': video_url,
            'topics': topics
        }
    

class PostUpdateSerializer(serializers.Serializer):
    """修改动态序列化器"""
    post_id = serializers.UUIDField(required=True)
    content = serializers.CharField(max_length=100, required=False)
    images = serializers.ListField(
        child=serializers.URLField(required=False),
        required=False,
        max_length=9
    )
    video_url = serializers.URLField(required=False, allow_null=True)
    topics = serializers.ListField(
        child=serializers.CharField(max_length=50),
        required=False
    )
    
    def validate_post_id(self, value):
        try:
            post = Post.objects.get(id=value)
            return post
        except Post.DoesNotExist:
            raise serializers.ValidationError("动态不存在")

class PostReviewSerializer(serializers.Serializer):
    """动态审核序列化器"""
    post_id = serializers.UUIDField(required=True)
    status = serializers.ChoiceField(choices=['approved', 'rejected'], required=True)
    review_comment = serializers.CharField(required=False, allow_blank=True)
    
    def validate_post_id(self, value):
        try:
            post = Post.objects.get(id=value)
            return post
        except Post.DoesNotExist:
            raise serializers.ValidationError("动态不存在")
        
class CommentCreateSerializer(serializers.Serializer):
    """创建评论序列化器"""
    post_id = serializers.UUIDField(required=True)
    content = serializers.CharField(required=True)
    images = serializers.ListField(
        child=serializers.URLField(required=False),
        required=False,
        max_length=4,
        error_messages={'max_length': '最多只能上传4张图片'}
    )
    parent_comment_id = serializers.UUIDField(required=False, allow_null=True)
    
    def validate_post_id(self, value):
        try:
            post = Post.objects.get(id=value, is_active=True)
            return post
        except Post.DoesNotExist:
            raise serializers.ValidationError("动态不存在")
    
    def validate_content(self, value):
        if len(value.strip()) == 0:
            raise serializers.ValidationError("评论内容不能为空")
        return value.strip()

class TopicPostSerializer(serializers.ModelSerializer):
    """话题下的动态序列化器"""
    author_info = serializers.SerializerMethodField()
    topic_names = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = [
            'id', 'content', 'content_type', 'images', 'video_url',
            'author_info', 'topic_names', 'view_count', 'like_count',
            'comment_count', 'created_at'
        ]
    
    def get_author_info(self, obj):
        return {
            'name': obj.author.name,
            'role': obj.author.get_role_display_name(),
            'avatar': obj.author.avatar_url or '',
            'child_name': obj.author.child_name if obj.author.user_type == 'parent' else None
        }
    
    def get_topic_names(self, obj):
        return [topic.name for topic in obj.topics.all()]
    
class PostDetailSerializer(serializers.ModelSerializer):
    """动态详情序列化器"""
    author_info = serializers.SerializerMethodField()
    topic_names = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = [
            'id', 'content', 'content_type', 'images', 'video_url',
            'author_info', 'topic_names', 'status', 'view_count', 
            'like_count', 'comment_count', 'is_liked', 'created_at'
        ]
    
    def get_author_info(self, obj):
        return {
            'name': obj.author.name,
            'role': obj.author.get_role_display_name(),
            'avatar': obj.author.avatar_url or '',
            'child_name': obj.author.child_name if obj.author.user_type == 'parent' else None
        }
    
    def get_topic_names(self, obj):
        return [topic.name for topic in obj.topics.all()]
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

class CommentSerializer(serializers.ModelSerializer):
    """评论序列化器"""
    author_info = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    reply_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = [
            'id', 'content', 'images', 'author_info', 'like_count',
            'is_liked', 'reply_count', 'created_at'
        ]
    
    def get_author_info(self, obj):
        return {
            'name': obj.author.name,
            'role': obj.author.get_role_display_name(),
            'avatar': obj.author.avatar_url or '',
            'child_name': obj.author.child_name if obj.author.user_type == 'parent' else None
        }
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False
    
    def get_reply_count(self, obj):
        return obj.replies.filter(is_active=True).count()

class PostListSerializer(serializers.ModelSerializer):
    """动态列表序列化器"""
    author_info = serializers.SerializerMethodField()
    topic_names = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    preview_content = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = [
            'id', 'preview_content', 'content_type', 'images', 'video_url',
            'author_info', 'topic_names', 'view_count', 'like_count',
            'comment_count', 'is_liked', 'created_at', 'status'
        ]
    
    def get_author_info(self, obj):
        # 显示格式：教职工显示自己名字，家长显示幼儿名字+家长角色
        if obj.author.user_type == 'staff':
            display_name = obj.author.name
            role = obj.author.get_role_display_name()
        else:
            display_name = obj.author.child_name or obj.author.name
            role = obj.author.get_role_display_name()
        
        return {
            'name': display_name,
            'role': role,
            'avatar': obj.author.avatar_url or ''
        }
    
    def get_topic_names(self, obj):
        return [topic.name for topic in obj.topics.all()]
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False
    
    def get_preview_content(self, obj):
        # 返回预览内容（前50个字符）
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content