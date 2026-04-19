from django.db import models
from django.core.validators import MaxLengthValidator
import uuid

class Topic(models.Model):
    """
    话题标签模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True, verbose_name='话题名称')
    usage_count = models.PositiveIntegerField(default=0, verbose_name='使用次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        verbose_name = '话题标签'
        verbose_name_plural = verbose_name
        db_table = 'topics'
        ordering = ['-usage_count', 'name']
    
    def __str__(self):
        return f"#{self.name}"

class Post(models.Model):
    """
    动态模型
    """
    POST_STATUS_CHOICES = (
        ('draft', '草稿'),
        ('pending', '待审核'),
        ('approved', '已发布'),
        ('rejected', '已拒绝'),
    )
    
    CONTENT_TYPE_CHOICES = (
        ('text', '纯文本'),
        ('image', '图文'),
        ('video', '视频'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='posts', verbose_name='发布者')
    content = models.TextField(
        validators=[MaxLengthValidator(100)],
        verbose_name='内容描述'
    )
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPE_CHOICES, default='text', verbose_name='内容类型')
    
    # 媒体文件
    images = models.JSONField(default=list, blank=True, verbose_name='图片列表')  # 存储图片URL列表
    video_url = models.URLField(max_length=500, blank=True, null=True, verbose_name='视频URL')
    
    # 话题关联
    topics = models.ManyToManyField(Topic, through='PostTopic', related_name='posts', verbose_name='话题标签')

    # 审核状态
    status = models.CharField(max_length=10, choices=POST_STATUS_CHOICES, default='pending', verbose_name='审核状态')
    reviewed_by = models.ForeignKey('users.User', on_delete=models.SET_NULL, null=True, blank=True, 
                                   related_name='reviewed_posts', verbose_name='审核人')
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name='审核时间')
    review_comment = models.TextField(blank=True, verbose_name='审核意见')
    
    # 统计信息
    view_count = models.PositiveIntegerField(default=0, verbose_name='浏览数')
    like_count = models.PositiveIntegerField(default=0, verbose_name='点赞数')
    comment_count = models.PositiveIntegerField(default=0, verbose_name='评论数')
    
    # 系统字段
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '动态'
        verbose_name_plural = verbose_name
        db_table = 'posts'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['author', 'status']),
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['author', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.author.name}的动态 - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    def save(self, *args, **kwargs):
        # 自动设置内容类型
        if self.video_url:
            self.content_type = 'video'
        elif self.images and len(self.images) > 0:
            self.content_type = 'image'
        else:
            self.content_type = 'text'
        
        # 如果是园长发布，自动审核通过
        if self.author.user_type == 'staff' and self.author.role == 'principal':
            self.status = 'approved'
        
        super().save(*args, **kwargs)


    def extract_topics_from_content(self):
        """从内容中提取话题标签"""
        import re
        topic_pattern = r'#([^#\s]+)'
        topics_found = re.findall(topic_pattern, self.content)
        return topics_found

class PostTopic(models.Model):
    """
    动态与话题的关联模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, verbose_name='动态')
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, verbose_name='话题')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='关联时间')
    
    class Meta:
        verbose_name = '动态话题关联'
        verbose_name_plural = verbose_name
        db_table = 'post_topics'
        unique_together = ['post', 'topic']

class Comment(models.Model):
    """
    评论模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name='所属动态')
    author = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='comments', verbose_name='评论者')
    parent_comment = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, 
                                      related_name='replies', verbose_name='父级评论')
    
    content = models.TextField(verbose_name='评论内容')
    images = models.JSONField(default=list, blank=True, verbose_name='评论图片')
    
    # 统计信息
    like_count = models.PositiveIntegerField(default=0, verbose_name='点赞数')
    
    # 系统字段
    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '评论'
        verbose_name_plural = verbose_name
        db_table = 'comments'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['post', 'created_at']),
            models.Index(fields=['author', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.author.name}的评论 - {self.content[:20]}..."

class PostLike(models.Model):
    """
    动态点赞模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes', verbose_name='动态')
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='post_likes', verbose_name='点赞用户')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='点赞时间')
    
    class Meta:
        verbose_name = '动态点赞'
        verbose_name_plural = verbose_name
        db_table = 'post_likes'
        unique_together = ['post', 'user']

class CommentLike(models.Model):
    """
    评论点赞模型
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='likes', verbose_name='评论')
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='comment_likes', verbose_name='点赞用户')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='点赞时间')
    
    class Meta:
        verbose_name = '评论点赞'
        verbose_name_plural = verbose_name
        db_table = 'comment_likes'
        unique_together = ['comment', 'user']