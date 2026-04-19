from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import authenticate, login, logout
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.core.files.storage import default_storage
import uuid

from .models import User, School
from .serializers import (
    UserRegisterSerializer, 
    UserLoginSerializer, 
    UserCreateSerializer,
    UserUpdateSerializer,
    UserProfileSerializer
)
from .permissions import IsPrincipalOrTeacher, IsPrincipalOnly
from apps.classes.models import Class


# ===================== 页面渲染视图（新增核心部分） =====================
def register_page(request):
    """
    注册页面渲染视图
    访问 /register/ 时，返回注册页面模板
    """
    return render(request, 'register.html')


def login_page(request):
    """
    登录页面渲染视图
    访问 /login/ 时，返回登录页面模板
    """
    return render(request, 'login.html')


def user_management_page(request):
    """
    用户管理页面渲染视图
    访问 /users/management/ 时，返回用户管理页面模板
    """
    return render(request, 'users/management.html')


@api_view(['POST'])
@permission_classes([])
def web_register(request):
    """
    Web管理后台注册接口 - 仅限园长注册
    POST /api/web/users/register/
    """
    serializer = UserRegisterSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            with transaction.atomic():
                # 创建幼儿园
                school_data = {
                    'name': serializer.validated_data['school_name'],
                    'address': serializer.validated_data['school_address']
                }
                school = School.objects.create(**school_data)
                
                # 创建园长用户
                user_data = {
                    'phone': serializer.validated_data['phone'],
                    'password': serializer.validated_data['password'],
                    'name': serializer.validated_data['teacher_name'],
                    'user_type': 'staff',
                    'role': 'principal',
                    'school': school,
                    'is_staff': True
                }
                user = User.objects.create_user(**user_data)

                return Response({
                    'code': 200,
                    'msg': '注册成功',
                    'data': {
                        'user_id': str(user.id),
                        'school_id': str(school.id)
                    }
                }, status=status.HTTP_201_CREATED)
                
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'注册失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([])
def web_login(request):
    """
    Web管理后台登录接口
    POST /api/web/login/
    """
    serializer = UserLoginSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response({
            'code': 400,
            'error_msg': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    phone = serializer.validated_data['phone']
    password = serializer.validated_data['password']
    
    # 验证用户身份
    user = authenticate(request, phone=phone, password=password)
    
    if user is not None:
        if not user.is_active:
            return Response({
                'code': 403,
                'error_msg': '用户已被禁用'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 检查用户角色（只允许教职工登录后台）
        if user.user_type != 'staff':
            return Response({
                'code': 403,
                'error_msg': '家长用户无法登录管理后台'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 登录用户
        login(request, user)
        
        # 序列化用户信息
        user_serializer = UserProfileSerializer(user)

        return Response({
            'code': 200,
            'msg': '登录成功',
            'data': {
                'user_id': str(user.id),
                'name': user.name,
                'role': user.get_role_display_name(),
                'avatar': user.avatar_url or '',
                'class_name': user.class_rel.class_name if user.class_rel else ''
            }
        })
    else:
        return Response({
            'code': 401,
            'error_msg': '手机号或密码错误'
        }, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def create_user(request):
    """
    创建用户接口
    POST /api/web/user/create/
    """
    serializer = UserCreateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            user_data = serializer.validated_data
            
            # 设置默认密码
            password = '123456'  # 初始密码
            
            # 处理班级关联
            class_rel = None
            if user_data.get('class_name'):
                try:
                    class_rel = Class.objects.get(
                        class_name=user_data['class_name'],
                        school=request.user.school
                    )
                except Class.DoesNotExist:
                    return Response({
                        'code': 404,
                        'error_msg': '班级不存在'
                    }, status=status.HTTP_404_NOT_FOUND)
            
            # 处理头像上传
            avatar_url = None
            if request.FILES.get('avatar'):
                avatar_file = request.FILES['avatar']
                # 生成唯一文件名
                ext = avatar_file.name.split('.')[-1]
                filename = f"avatars/{uuid.uuid4()}.{ext}"
                # 保存文件
                file_path = default_storage.save(filename, avatar_file)
                # 获取文件URL
                avatar_url = request.build_absolute_uri(settings.MEDIA_URL + file_path)
            elif user_data.get('avatar'):
                avatar_url = user_data.get('avatar')

            # 创建用户
            user = User.objects.create_user(
                phone=user_data['phone'],
                password=password,
                name=user_data['name'],
                user_type=user_data['user_type'],
                role=user_data['role'],
                school=request.user.school,
                class_rel=class_rel,
                avatar_url=avatar_url,
                child_name=user_data.get('child_name')
            )

            return Response({
                'code': 200,
                'msg': '创建成功',
                'data': {
                    'user_id': str(user.id)
                }
            })
            
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'创建用户失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def update_user(request):
    """
    修改用户信息接口
    POST /api/web/user/update/
    """
    serializer = UserUpdateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            user_data = serializer.validated_data
            user_id = user_data['user_id']
            
            # 获取用户（确保属于同一幼儿园）
            user = get_object_or_404(
                User, 
                id=user_id, 
                school=request.user.school,
                is_active=True
            )
            
            # 更新用户信息
            if 'name' in user_data:
                user.name = user_data['name']
            if 'phone' in user_data:
                user.phone = user_data['phone']
            if 'child_name' in user_data:
                user.child_name = user_data['child_name']
            
            # 处理头像更新
            if request.FILES.get('avatar'):
                avatar_file = request.FILES['avatar']
                # 生成唯一文件名
                ext = avatar_file.name.split('.')[-1]
                filename = f"avatars/{uuid.uuid4()}.{ext}"
                # 保存文件
                file_path = default_storage.save(filename, avatar_file)
                # 获取文件URL
                user.avatar_url = request.build_absolute_uri(settings.MEDIA_URL + file_path)
            elif 'avatar' in user_data:
                user.avatar_url = user_data.get('avatar')

            # 处理班级关联
            if 'class_name' in user_data:
                if user_data['class_name']:
                    try:
                        class_rel = Class.objects.get(
                            class_name=user_data['class_name'],
                            school=request.user.school
                        )
                        user.class_rel = class_rel
                    except Class.DoesNotExist:
                        return Response({
                            'code': 404,
                            'error_msg': '班级不存在'
                        }, status=status.HTTP_404_NOT_FOUND)
                else:
                    user.class_rel = None
            
            user.save()
            
            return Response({
                'code': 200,
                'msg': '修改成功'
            })
            
        except User.DoesNotExist:
            return Response({
                'code': 404,
                'error_msg': '用户不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'修改用户信息失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def delete_user(request):
    """
    删除用户接口（软删除）
    POST /api/web/user/delete/
    """
    user_id = request.data.get('user_id')
    
    if not user_id:
        return Response({
            'code': 400,
            'error_msg': '用户ID不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(id=user_id, school=request.user.school, is_active=True)
        
        # 软删除（设置 is_active=False）
        user.is_active = False
        user.save()

        return Response({
            'code': 200,
            'msg': '删除成功'
        })
        
    except User.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '用户不存在'
        }, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def get_user_list(request):
    """
    获取用户列表接口
    GET /api/web/user/list/
    支持参数：page, page_size, user_type, role, class_name, keyword
    """
    # 获取查询参数
    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 10))
    user_type = request.GET.get('user_type', None)
    role = request.GET.get('role', None)
    class_name = request.GET.get('class_name', None)
    keyword = request.GET.get('keyword', None)
    
    # 构建查询集
    queryset = User.objects.filter(school=request.user.school, is_active=True)
    
    # 应用筛选条件
    if user_type:
        queryset = queryset.filter(user_type=user_type)
    
    if role:
        queryset = queryset.filter(role=role)
    
    if class_name:
        queryset = queryset.filter(class_rel__class_name=class_name)
    
    if keyword:
        queryset = queryset.filter(
            models.Q(name__icontains=keyword) | 
            models.Q(phone__icontains=keyword) |
            models.Q(child_name__icontains=keyword)
        )
    
    # 计算总数量
    total_count = queryset.count()
    
    # 分页
    start = (page - 1) * page_size
    end = start + page_size
    users = queryset[start:end]
    
    # 构建返回数据
    user_list = []
    for user in users:
        user_data = {
            'id': str(user.id),
            'name': user.name,
            'phone': user.phone,
            'role': user.get_role_display_name(),
            'role_value': user.role,
            'class_name': user.class_rel.class_name if user.class_rel else '',
            'child_name': user.child_name,
            'status': 'active' if user.is_active else 'inactive',
            'avatar': user.avatar_url,
            'user_type': user.user_type
        }
        user_list.append(user_data)
    
    return Response({
        'code': 200,
        'data': {
            'users': user_list,
            'total_count': total_count
        }
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def web_logout(request):
    """
    退出登录接口
    POST /api/web/logout/
    """
    logout(request)
    return Response({
        'code': 200,
        'msg': '退出成功'
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_profile(request):
    """
    获取用户个人信息
    GET /api/web/user/profile/
    """
    serializer = UserProfileSerializer(request.user)
    return Response({
        'code': 200,
        'data': serializer.data
    })