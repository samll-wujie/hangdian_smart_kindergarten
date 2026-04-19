from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.core.paginator import Paginator
import re

from .models import Post, Comment, Topic, PostLike, CommentLike
from .serializers import (
    PostCreateSerializer, PostUpdateSerializer, PostReviewSerializer,
    CommentCreateSerializer, PostDetailSerializer, CommentSerializer,
    PostListSerializer, TopicPostSerializer
)
from apps.users.permissions import IsPrincipalOrTeacher, IsPrincipalOnly, IsParentOnly


# ===================== 页面渲染视图（新增核心部分） =====================
def post_page(request):
    """
    动态页面渲染视图
    访问 /posts/ 时，返回动态页面模板
    """
    return render(request, 'posts/post.html')

def posts_management_page(request):
    """
    动态管理页面渲染视图
    访问 /posts/management/ 时，返回动态管理页面模板
    """
    return render(request, 'posts/management.html')




@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def create_post(request):
    """
    发布动态接口
    POST /api/web/post/create/
    """
    serializer = PostCreateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            with transaction.atomic():
                # 处理文件上传和获取动态数据
                post_data = serializer.save(author=request.user)
                
                # 创建动态
                post = Post.objects.create(
                    author=request.user,
                    content=post_data['content'],
                    images=post_data['images'],
                    video_url=post_data['video_url']
                )
                
                # 处理话题标签
                topics = post_data['topics']
                if not topics:
                    # 从内容中提取话题
                    topics_found = post.extract_topics_from_content()
                    topics.extend(topics_found)

                # 创建或获取话题标签
                for topic_name in set(topics):  # 去重
                    if topic_name.strip():
                        topic, created = Topic.objects.get_or_create(
                            name=topic_name.strip().lower()
                        )
                        if not created:
                            topic.usage_count += 1
                            topic.save()
                        post.topics.add(topic)
                
                # 更新动态状态（如果是园长发布，自动审核通过）
                if request.user.user_type == 'staff' and request.user.role == 'principal':
                    post.status = 'approved'
                    post.save()
                
                return Response({
                    'code': 200,
                    'msg': '发布成功' if post.status == 'approved' else '已提交审核',
                    'data': {
                        'post_id': str(post.id),
                        'status': post.status
                    }
                })
                
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'发布动态失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_post(request):
    """
    修改动态接口
    POST /api/web/post/update/
    """
    serializer = PostUpdateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            post = serializer.validated_data['post_id']
            
            # 验证权限：只能修改自己的动态
            if post.author != request.user:
                return Response({
                    'code': 403,
                    'error_msg': '只能修改自己的动态'
                }, status=status.HTTP_403_FORBIDDEN)
            
            # 更新动态内容
            update_fields = []
            if 'content' in serializer.validated_data:
                post.content = serializer.validated_data['content']
                update_fields.append('content')
            
            if 'images' in serializer.validated_data:
                post.images = serializer.validated_data['images']
                update_fields.append('images')
            
            if 'video_url' in serializer.validated_data:
                post.video_url = serializer.validated_data['video_url']
                update_fields.append('video_url')
            
            if update_fields:
                post.save(update_fields=update_fields)
            
            # 处理话题标签
            if 'topics' in serializer.validated_data:
                # 清除原有话题
                post.topics.clear()
                
                # 添加新话题
                for topic_name in set(serializer.validated_data['topics']):
                    if topic_name.strip():
                        topic, created = Topic.objects.get_or_create(
                            name=topic_name.strip().lower()
                        )
                        if not created:
                            topic.usage_count += 1
                            topic.save()
                        post.topics.add(topic)
            
            return Response({
                'code': 200,
                'msg': '修改成功'
            })
            
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'修改动态失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOnly])
def review_post(request):
    """
    审核动态接口（仅园长）
    POST /api/web/post/review/
    """
    serializer = PostReviewSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            post = serializer.validated_data['post_id']
            status = serializer.validated_data['status']
            review_comment = serializer.validated_data.get('review_comment', '')
            
            # 验证权限：只能审核自己幼儿园的动态
            if post.author.school != request.user.school:
                return Response({
                    'code': 403,
                    'error_msg': '无权审核该动态'
                }, status=status.HTTP_403_FORBIDDEN)
            
            # 更新审核状态
            post.status = status
            post.reviewed_by = request.user
            post.review_comment = review_comment
            post.save()
            
            return Response({
                'code': 200,
                'msg': '审核完成'
            })
            
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'审核动态失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def delete_post(request):
    """
    删除动态接口（软删除）
    POST /api/web/post/delete/
    """
    post_id = request.data.get('post_id')
    
    if not post_id:
        return Response({
            'code': 400,
            'error_msg': '动态ID不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        post = get_object_or_404(Post, id=post_id, is_active=True)

        # 验证权限：只能删除自己的动态，或者园长可以删除本园动态
        can_delete = (
            post.author == request.user or 
            (request.user.user_type == 'staff' and request.user.role == 'principal' and 
             post.author.school == request.user.school)
        )
        
        if not can_delete:
            return Response({
                'code': 403,
                'error_msg': '无权删除该动态'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 软删除
        post.is_active = False
        post.save()
        
        return Response({
            'code': 200,
            'msg': '删除成功'
        })
        
    except Post.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '动态不存在'
        }, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsParentOnly])
def create_comment(request):
    """
    发布评论接口（仅家长）
    POST /api/web/comment/create/
    """
    serializer = CommentCreateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            post = serializer.validated_data['post_id']
            parent_comment_id = serializer.validated_data.get('parent_comment_id')
            
            # 检查动态是否可评论
            if post.status != 'approved' or not post.is_active:
                return Response({
                    'code': 400,
                    'error_msg': '该动态不可评论'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 创建评论
            comment_data = {
                'post': post,
                'author': request.user,
                'content': serializer.validated_data['content'],
                'images': serializer.validated_data.get('images', [])
            }

            if parent_comment_id:
                try:
                    parent_comment = Comment.objects.get(id=parent_comment_id, is_active=True)
                    comment_data['parent_comment'] = parent_comment
                except Comment.DoesNotExist:
                    return Response({
                        'code': 404,
                        'error_msg': '父级评论不存在'
                    }, status=status.HTTP_404_NOT_FOUND)
            
            comment = Comment.objects.create(**comment_data)
            
            # 更新动态评论数
            post.comment_count = post.comments.filter(is_active=True).count()
            post.save()
            
            return Response({
                'code': 200,
                'msg': '评论成功',
                'data': {
                    'comment_id': str(comment.id)
                }
            })
            
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'发布评论失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOnly])
def delete_comment(request):
    """
    删除评论接口（仅园长）
    POST /api/web/comment/delete/
    """
    comment_id = request.data.get('comment_id')
    
    if not comment_id:
        return Response({
            'code': 400,
            'error_msg': '评论ID不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        comment = get_object_or_404(Comment, id=comment_id, is_active=True)

        # 验证权限：只能删除自己幼儿园的评论
        if comment.author.school != request.user.school:
            return Response({
                'code': 403,
                'error_msg': '无权删除该评论'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 软删除评论
        comment.is_active = False
        comment.save()
        
        # 更新动态评论数
        comment.post.comment_count = comment.post.comments.filter(is_active=True).count()
        comment.post.save()
        
        return Response({
            'code': 200,
            'msg': '删除成功'
        })
        
    except Comment.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '评论不存在'
        }, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_post_list(request):
    """
    获取动态列表接口
    GET /api/web/post/list/
    """
    try:
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
        
        # 只显示已审核通过的动态
        posts = Post.objects.filter(
            status='approved',
            is_active=True,
            author__school=request.user.school  # 只显示本幼儿园的动态
        ).select_related('author').prefetch_related('topics').order_by('-created_at')
        
        # 分页
        paginator = Paginator(posts, page_size)
        page_obj = paginator.get_page(page)
        
        serializer = PostListSerializer(
            page_obj, 
            many=True, 
            context={'request': request}
        )

        return Response({
            'code': 200,
            'data': {
                'posts': serializer.data,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total_count': paginator.count,
                    'total_pages': paginator.num_pages,
                    'has_next': page_obj.has_next(),
                    'has_previous': page_obj.has_previous()
                }
            }
        })
        
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'获取动态列表失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_post_detail(request, post_id):
    """
    获取动态详情接口
    GET /api/web/post/detail/<uuid:post_id>/
    """
    try:
        post = get_object_or_404(
            Post, 
            id=post_id, 
            is_active=True,
            author__school=request.user.school  # 只能查看本幼儿园的动态
        )
        
        # 增加浏览数
        post.view_count += 1
        post.save(update_fields=['view_count'])
        
        serializer = PostDetailSerializer(post, context={'request': request})
        
        return Response({
            'code': 200,
            'data': serializer.data
        })
        
    except Post.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '动态不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_post_comments(request, post_id):
    """
    获取动态评论列表接口
    GET /api/web/post/<uuid:post_id>/comments/
    """
    try:
        post = get_object_or_404(
            Post, 
            id=post_id, 
            is_active=True,
            author__school=request.user.school
        )
        
        # 获取顶级评论（非回复）
        comments = Comment.objects.filter(
            post=post,
            parent_comment__isnull=True,
            is_active=True
        ).select_related('author').order_by('-created_at')
        
        serializer = CommentSerializer(
            comments, 
            many=True, 
            context={'request': request}
        )
        
        return Response({
            'code': 200,
            'data': {
                'post_id': str(post.id),
                'comments': serializer.data
            }
        })
        
    except Post.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '动态不存在'
        }, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def like_post(request):
    """
    点赞动态接口
    POST /api/web/post/like/
    """
    post_id = request.data.get('post_id')
    
    if not post_id:
        return Response({
            'code': 400,
            'error_msg': '动态ID不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        post = get_object_or_404(Post, id=post_id, is_active=True)
        
        # 检查是否已点赞
        like, created = PostLike.objects.get_or_create(
            post=post,
            user=request.user
        )

        if created:
            # 新增点赞
            post.like_count += 1
            post.save()
            msg = '点赞成功'
        else:
            # 取消点赞
            like.delete()
            post.like_count = max(0, post.like_count - 1)
            post.save()
            msg = '取消点赞'
        
        return Response({
            'code': 200,
            'msg': msg,
            'data': {
                'like_count': post.like_count,
                'is_liked': created
            }
        })
        
    except Post.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '动态不存在'
        }, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_topic_posts(request, topic_name):
    """
    获取话题下的动态列表接口
    GET /api/web/topic/<str:topic_name>/posts/
    """
    try:
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
        
        # 获取话题
        topic = get_object_or_404(Topic, name=topic_name.lower())
        
        # 获取该话题下的动态
        posts = Post.objects.filter(
            topics=topic,
            status='approved',
            is_active=True,
            author__school=request.user.school
        ).select_related('author').prefetch_related('topics').order_by('-created_at')
        
        # 分页
        paginator = Paginator(posts, page_size)
        page_obj = paginator.get_page(page)
        
        serializer = TopicPostSerializer(
            page_obj, 
            many=True, 
            context={'request': request}
        )

        return Response({
            'code': 200,
            'data': {
                'topic': topic.name,
                'posts': serializer.data,
                'pagination': {
                    'page': page,
                    'page_size': page_size,
                    'total_count': paginator.count,
                    'total_pages': paginator.num_pages
                }
            }
        })
        
    except Topic.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '话题不存在'
        }, status=status.HTTP_404_NOT_FOUND)