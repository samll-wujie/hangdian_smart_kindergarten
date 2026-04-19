from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db import transaction

from .models import Grade, Class, ClassStudentRelation
from .serializers import (
    GradeSerializer, ClassCreateSerializer, ClassUpdateSerializer,
    ClassDetailSerializer, ClassListSerializer, ClassStudentRelationSerializer
)
from apps.users.permissions import IsPrincipalOnly

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_grades(request):
    """
    获取所有年级列表
    GET /api/web/grades/
    """
    grades = Grade.objects.all().order_by('display_order')
    serializer = GradeSerializer(grades, many=True)
    
    return Response({
        'code': 200,
        'data': serializer.data
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOnly])
def create_class(request):
    """
    创建班级接口（仅园长）
    POST /api/web/class/create/
    """
    serializer = ClassCreateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            class_name = serializer.validated_data['class_name']
            grade = serializer.validated_data['grade']
            
            # 检查班级名称是否已存在（同一幼儿园内）
            if Class.objects.filter(
                school=request.user.school, 
                class_name=class_name,
                is_active=True
            ).exists():
                return Response({
                    'code': 400,
                    'error_msg': '该班级名称已存在'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 创建班级
            class_obj = Class.objects.create(
                class_name=class_name,
                grade=grade,
                school=request.user.school
            )

            return Response({
                'code': 200,
                'msg': '创建成功',
                'data': {
                    'class_id': str(class_obj.id),
                    'class_name': class_obj.class_name,
                    'grade_name': grade.display_name
                }
            })
            
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'创建班级失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOnly])
def update_class(request):
    """
    修改班级信息接口（仅园长）
    POST /api/web/class/update/
    """
    serializer = ClassUpdateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            class_obj = serializer.validated_data['class_id']
            class_name = serializer.validated_data.get('class_name')
            grade = serializer.validated_data.get('grade')
            
            # 验证班级属于当前用户的幼儿园
            if class_obj.school != request.user.school:
                return Response({
                    'code': 403,
                    'error_msg': '无权操作该班级'
                }, status=status.HTTP_403_FORBIDDEN)
            
            # 更新班级信息
            update_fields = []
            if class_name is not None:
                class_obj.class_name = class_name
                update_fields.append('class_name')
            
            if grade is not None:
                class_obj.grade = grade
                update_fields.append('grade')
            
            if update_fields:
                class_obj.save(update_fields=update_fields)

            
            return Response({
                'code': 200,
                'msg': '修改成功',
                'data': {
                    'class_id': str(class_obj.id),
                    'class_name': class_obj.class_name,
                    'grade_name': class_obj.grade.display_name
                }
            })
            
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'修改班级失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOnly])
def delete_class(request):
    """
    删除班级接口（仅园长，软删除）
    POST /api/web/class/delete/
    """
    class_id = request.data.get('class_id')
    
    if not class_id:
        return Response({
            'code': 400,
            'error_msg': '班级ID不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        class_obj = get_object_or_404(Class, id=class_id, is_active=True)
        
        # 验证班级属于当前用户的幼儿园
        if class_obj.school != request.user.school:
            return Response({
                'code': 403,
                'error_msg': '无权操作该班级'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 检查班级是否有用户关联
        if class_obj.users.filter(is_active=True).exists():
            return Response({
                'code': 400,
                'error_msg': '该班级下有关联用户，无法删除'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 软删除班级
        class_obj.is_active = False
        class_obj.save()
        
        return Response({
            'code': 200,
            'msg': '删除成功'
        })
        
    except Class.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '班级不存在'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_class_list(request):
    """
    获取班级列表接口
    GET /api/web/class/list/
    """
    try:
        # 只返回当前幼儿园的班级
        classes = Class.objects.filter(
            school=request.user.school, 
            is_active=True
        ).order_by('grade__display_order', 'display_order', 'class_name')
        
        serializer = ClassListSerializer(classes, many=True)
        
        return Response({
            'code': 200,
            'data': serializer.data
        })
        
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'获取班级列表失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_class_detail(request, class_id):
    """
    获取班级详情接口
    GET /api/web/class/detail/<uuid:class_id>/
    """
    try:
        class_obj = get_object_or_404(Class, id=class_id, is_active=True)
        
        # 验证权限（只能查看自己幼儿园的班级）
        if class_obj.school != request.user.school:
            return Response({
                'code': 403,
                'error_msg': '无权查看该班级'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = ClassDetailSerializer(class_obj)
        
        return Response({
            'code': 200,
            'data': serializer.data
        })
        
    except Class.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '班级不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_class_students(request, class_id):
    """
    获取班级学生列表接口
    GET /api/web/class/<uuid:class_id>/students/
    """
    try:
        class_obj = get_object_or_404(Class, id=class_id, is_active=True)
        
        # 验证权限
        if class_obj.school != request.user.school:
            return Response({
                'code': 403,
                'error_msg': '无权查看该班级'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 获取班级学生关系
        relations = ClassStudentRelation.objects.filter(
            class_rel=class_obj, 
            is_active=True
        ).select_related('student_user')
        
        serializer = ClassStudentRelationSerializer(relations, many=True)
        
        return Response({
            'code': 200,
            'data': {
                'class_info': {
                    'id': str(class_obj.id),
                    'class_name': class_obj.class_name,
                    'grade_name': class_obj.grade.display_name
                },
                'students': serializer.data
            }
        })
        
    except Class.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '班级不存在'
        }, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOnly])
def add_student_to_class(request):
    """
    添加学生到班级接口（仅园长）
    POST /api/web/class/student/add/
    """
    class_id = request.data.get('class_id')
    student_user_id = request.data.get('student_user_id')
    
    if not class_id or not student_user_id:
        return Response({
            'code': 400,
            'error_msg': '班级ID和学生用户ID不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        with transaction.atomic():
            class_obj = get_object_or_404(Class, id=class_id, is_active=True)
            student_user = get_object_or_404(
                'users.User', 
                id=student_user_id, 
                user_type='parent',
                is_active=True
            )
            
            # 验证权限
            if class_obj.school != request.user.school or student_user.school != request.user.school:
                return Response({
                    'code': 403,
                    'error_msg': '无权操作'
                }, status=status.HTTP_403_FORBIDDEN)
            
            # 检查是否已存在关系
            if ClassStudentRelation.objects.filter(
                class_rel=class_obj, 
                student_user=student_user,
                is_active=True
            ).exists():
                return Response({
                    'code': 400,
                    'error_msg': '该学生已在该班级中'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 创建关系
            relation = ClassStudentRelation.objects.create(
                class_rel=class_obj,
                student_user=student_user
            )
            
            # 更新用户的班级关联
            student_user.class_rel = class_obj
            student_user.save()
            
            return Response({
                'code': 200,
                'msg': '添加成功',
                'data': {
                    'relation_id': str(relation.id)
                }
            })
            
    except (Class.DoesNotExist, 'users.User'.DoesNotExist):
        return Response({
            'code': 404,
            'error_msg': '班级或学生不存在'
        }, status=status.HTTP_404_NOT_FOUND)