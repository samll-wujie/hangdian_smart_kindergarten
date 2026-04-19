from django.shortcuts import render

from rest_framework import status

# ===================== 页面渲染视图 =====================
def lesson_plans_management_page(request):
    """
    教学计划管理页面渲染视图
    访问 /lessons/management/ 时，返回教学计划管理页面模板
    """
    return render(request, 'lessons/management.html')
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import Q, Avg, Count
from datetime import date, timedelta
import json

from .models import LessonPlan, LessonPlanImage, LessonTemplate, LessonAttendance, LessonEvaluation
from .serializers import (
    LessonPlanCreateSerializer, LessonPlanUpdateSerializer, LessonPlanImageSerializer,
    WeeklyLessonPlanSerializer, LessonTemplateSerializer, LessonAttendanceSerializer,
    LessonEvaluationSerializer, TeachingSummarySerializer
)
from apps.users.permissions import IsPrincipalOrTeacher
# from apps.users.permissions import Grade, Class

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def publish_lesson_plan(request):
    """
    发布本周教学计划接口
    POST /api/web/lesson/publish/
    """
    serializer = LessonPlanCreateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            with transaction.atomic():
                week_start_date = serializer.validated_data['week_start_date']
                lesson_data = serializer.validated_data['lesson_data']
                grade_name = serializer.validated_data['grade']
                class_name = serializer.validated_data.get('class_rel')
                
                # 检查是否已存在本周教学计划
                if LessonPlan.objects.filter(
                    week_start_date=week_start_date,
                    school=request.user.school,
                    is_active=True
                ).exists():
                    return Response({
                        'code': 400,
                        'error_msg': '该周教学计划已存在，请使用修改功能'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # 获取年级和班级对象
                try:
                    grade = Grade.objects.get(name=grade_name, is_active=True)
                except Grade.DoesNotExist:
                    return Response({
                        'code': 400,
                        'error_msg': '无效的年级'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                class_rel = None
                if class_name:
                    try:
                        class_rel = Class.objects.get(
                            class_name=class_name,
                            school=request.user.school,
                            is_active=True
                        )
                    except Class.DoesNotExist:
                        return Response({
                            'code': 400,
                            'error_msg': '无效的班级'
                        }, status=status.HTTP_400_BAD_REQUEST)
                
                # 创建教学计划项
                created_lessons = []
                for item_data in lesson_data:
                    # 计算结束时间（基于课时）
                    start_time = item_data['time']
                    duration_minutes = item_data.get('duration_minutes', 45)
                    
                    # 简单的结束时间计算（实际项目中需要更精确的计算）
                    from datetime import datetime, time
                    start_dt = datetime.combine(date.today(), start_time)
                    end_dt = start_dt + timedelta(minutes=duration_minutes)
                    end_time = end_dt.time()
                    
                    lesson_plan = LessonPlan.objects.create(
                        week_start_date=week_start_date,
                        school=request.user.school,
                        grade=grade,
                        class_rel=class_rel,
                        teacher=request.user,  # 默认创建者为授课教师
                        created_by=request.user,
                        end_time=end_time,
                        **item_data
                    )
                    created_lessons.append(lesson_plan)
                
                # 生成教学计划图片（模拟）
                image_url = generate_lesson_plan_image(created_lessons, week_start_date, grade)
                
                # 保存教学计划图片记录
                lesson_plan_image, created = LessonPlanImage.objects.update_or_create(
                    week_start_date=week_start_date,
                    school=request.user.school,
                    grade=grade,
                    defaults={
                        'image_url': image_url,
                        'published_by': request.user,
                        'is_published': True,
                        'published_at': date.today()
                    }
                )
                
                return Response({
                    'code': 200,
                    'msg': '发布成功',
                    'data': {
                        'image_url': image_url,
                        'week_start_date': week_start_date.isoformat(),
                        'lesson_count': len(created_lessons),
                        'grade': grade.display_name
                    }
                })
        
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'发布教学计划失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def update_lesson_plan(request):
    """
    修改/删除教学计划接口
    POST /api/web/lesson/update/
    """
    week_start_date_str = request.data.get('week_start_date')
    lesson_data = request.data.get('lesson_data', [])
    grade_name = request.data.get('grade')
    action = request.data.get('action', 'update')  # update or delete
    
    if not week_start_date_str or not grade_name:
        return Response({
            'code': 400,
            'error_msg': '周开始日期和年级不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        week_start_date = date.fromisoformat(week_start_date_str)
        
        # 获取年级对象
        grade = Grade.objects.get(name=grade_name, is_active=True)
        
        with transaction.atomic():
            # 获取指定周的教学计划
            lesson_plans = LessonPlan.objects.filter(
                week_start_date=week_start_date,
                school=request.user.school,
                grade=grade,
                is_active=True
            )
            
            if not lesson_plans.exists():
                return Response({
                    'code': 404,
                    'error_msg': '该周教学计划不存在'
                }, status=status.HTTP_404_NOT_FOUND)
            
            if action == 'delete':
                # 软删除教学计划
                lesson_plans.update(is_active=False)
        
                # 更新教学计划图片状态
                LessonPlanImage.objects.filter(
                    week_start_date=week_start_date,
                    school=request.user.school,
                    grade=grade
                ).update(is_published=False)
                
                return Response({
                    'code': 200,
                    'msg': '删除成功'
                })
            
            else:  # update
                # 删除原有教学计划项
                lesson_plans.update(is_active=False)
                
                # 创建新的教学计划项
                created_lessons = []
                for item_data in lesson_data:
                    # 计算结束时间
                    start_time = item_data['time']
                    duration_minutes = item_data.get('duration_minutes', 45)
                    
                    from datetime import datetime, time
                    start_dt = datetime.combine(date.today(), start_time)
                    end_dt = start_dt + timedelta(minutes=duration_minutes)
                    end_time = end_dt.time()
                    
                    lesson_plan = LessonPlan.objects.create(
                        week_start_date=week_start_date,
                        school=request.user.school,
                        grade=grade,
                        teacher=request.user,
                        created_by=request.user,
                        end_time=end_time,
                        **item_data
                    )
                    created_lessons.append(lesson_plan)
                
                # 更新教学计划图片
                image_url = generate_lesson_plan_image(created_lessons, week_start_date, grade)
                LessonPlanImage.objects.filter(
                    week_start_date=week_start_date,
                    school=request.user.school,
                    grade=grade
                ).update(
                    image_url=image_url,
                    published_by=request.user,
                    is_published=True,
                    published_at=date.today()
                )
                
                return Response({
                    'code': 200,
                    'msg': '修改成功',
                    'data': {
                        'image_url': image_url,
                        'week_start_date': week_start_date.isoformat()
                    }
                })
                
    except ValueError:
        return Response({
            'code': 400,
            'error_msg': '日期格式错误'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Grade.DoesNotExist:
        return Response({
            'code': 400,
            'error_msg': '无效的年级'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'操作失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_current_week_lesson_plan(request):
    """
    获取本周教学计划接口
    GET /api/web/lesson/current-week/
    """
    try:
        # 获取本周开始日期（周一）
        today = date.today()
        week_start_date = today - timedelta(days=today.weekday())
        
        # 获取本周教学计划
        lesson_plans = LessonPlan.objects.filter(
            week_start_date=week_start_date,
            school=request.user.school,
            is_active=True
        ).select_related('grade', 'class_rel', 'teacher').order_by('weekday', 'start_time')

        if not lesson_plans.exists():
            return Response({
                'code': 404,
                'error_msg': '本周教学计划未发布'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 获取教学计划图片
        try:
            # 获取第一个教学计划的年级（假设同一周同一学校可能有多个年级的教学计划）
            first_grade = lesson_plans.first().grade
            lesson_plan_image = LessonPlanImage.objects.get(
                week_start_date=week_start_date,
                school=request.user.school,
                grade=first_grade,
                is_published=True
            )
            image_data = LessonPlanImageSerializer(lesson_plan_image).data
        except LessonPlanImage.DoesNotExist:
            image_data = None
        
        # 按星期组织数据
        weekly_data = {
            'week_start_date': week_start_date,
            'week_end_date': week_start_date + timedelta(days=6),
            'week_number': lesson_plans.first().week_number,
            'lesson_plans': lesson_plans
        }
        serializer = WeeklyLessonPlanSerializer(weekly_data)
        
        return Response({
            'code': 200,
            'data': {
                'plan_info': serializer.data,
                'image_info': image_data
            }
        })
        
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'获取教学计划失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_lesson_plan_by_week(request):
    """
    根据周开始日期获取教学计划接口
    GET /api/web/lesson/week/
    """
    week_start_date_str = request.GET.get('week_start_date')
    
    if not week_start_date_str:
        return Response({
            'code': 400,
            'error_msg': '周开始日期参数不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        week_start_date = date.fromisoformat(week_start_date_str)
        
        # 验证是否为周一
        if week_start_date.weekday() != 0:
            return Response({
                'code': 400,
                'error_msg': '周开始日期必须是周一'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 获取指定周教学计划
        lesson_plans = LessonPlan.objects.filter(
            week_start_date=week_start_date,
            school=request.user.school,
            is_active=True
        ).select_related('grade', 'class_rel', 'teacher').order_by('weekday', 'start_time')
        
        if not lesson_plans.exists():
            return Response({
                'code': 404,
                'error_msg': '该周教学计划不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 获取教学计划图片
        try:
            first_grade = lesson_plans.first().grade
            lesson_plan_image = LessonPlanImage.objects.get(
                week_start_date=week_start_date,
                school=request.user.school,
                grade=first_grade
            )
            image_data = LessonPlanImageSerializer(lesson_plan_image).data
        except LessonPlanImage.DoesNotExist:
            image_data = None
        
        # 组织数据
        weekly_data = {
            'week_start_date': week_start_date,
            'week_end_date': week_start_date + timedelta(days=6),
            'week_number': lesson_plans.first().week_number,
            'lesson_plans': lesson_plans
        }

        serializer = WeeklyLessonPlanSerializer(weekly_data)
        
        return Response({
            'code': 200,
            'data': {
                'plan_info': serializer.data,
                'image_info': image_data
            }
        })
        
    except ValueError:
        return Response({
            'code': 400,
            'error_msg': '日期格式错误'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'获取教学计划失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def create_lesson_template(request):
    """
    创建教学计划模板接口
    POST /api/web/lesson/template/create/
    """
    name = request.data.get('name')
    description = request.data.get('description', '')
    template_data = request.data.get('template_data')
    grade_name = request.data.get('grade')
    
    if not name or not template_data or not grade_name:
        return Response({
            'code': 400,
            'error_msg': '模板名称、数据和年级不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # 获取年级对象
        grade = Grade.objects.get(name=grade_name, is_active=True)
        
        # 验证模板数据格式
        if not isinstance(template_data, list):
            return Response({
                'code': 400,
                'error_msg': '模板数据格式错误'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        template = LessonTemplate.objects.create(
            name=name,
            description=description,
            template_data=template_data,
            school=request.user.school,
            grade=grade,
            created_by=request.user
        )

        return Response({
            'code': 200,
            'msg': '创建成功',
            'data': {
                'template_id': str(template.id)
            }
        })
        
    except Grade.DoesNotExist:
        return Response({
            'code': 400,
            'error_msg': '无效的年级'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'创建模板失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def get_lesson_templates(request):
    """
    获取教学计划模板列表接口
    GET /api/web/lesson/templates/
    """
    try:
        templates = LessonTemplate.objects.filter(
            school=request.user.school,
            is_active=True
        ).select_related('grade').order_by('-usage_count', '-created_at')
        
        serializer = LessonTemplateSerializer(templates, many=True)
        
        return Response({
            'code': 200,
            'data': serializer.data
        })
        
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'获取模板列表失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def apply_lesson_template(request):
    """
    应用教学计划模板接口
    POST /api/web/lesson/template/apply/
    """
    template_id = request.data.get('template_id')
    week_start_date = request.data.get('week_start_date')
    
    if not template_id or not week_start_date:
        return Response({
            'code': 400,
            'error_msg': '模板ID和周开始日期不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        week_start_date = date.fromisoformat(week_start_date)
        template = get_object_or_404(
            LessonTemplate, 
            id=template_id, 
            school=request.user.school,
            is_active=True
        )
        
        with transaction.atomic():
            # 检查是否已存在教学计划
            if LessonPlan.objects.filter(
                week_start_date=week_start_date,
                school=request.user.school,
                grade=template.grade,
                is_active=True
            ).exists():
                return Response({
                    'code': 400,
                    'error_msg': '该周教学计划已存在'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 应用模板创建教学计划
            created_lessons = []
            for item_data in template.template_data:
                # 计算结束时间
                start_time = item_data['time']
                duration_minutes = item_data.get('duration_minutes', 45)
                
                from datetime import datetime, time
                start_dt = datetime.combine(date.today(), start_time)
                end_dt = start_dt + timedelta(minutes=duration_minutes)
                end_time = end_dt.time()

                lesson_plan = LessonPlan.objects.create(
                    week_start_date=week_start_date,
                    school=request.user.school,
                    grade=template.grade,
                    teacher=request.user,
                    created_by=request.user,
                    end_time=end_time,
                    **item_data
                )
                created_lessons.append(lesson_plan)
            
            # 生成图片
            image_url = generate_lesson_plan_image(created_lessons, week_start_date, template.grade)
            LessonPlanImage.objects.create(
                week_start_date=week_start_date,
                school=request.user.school,
                grade=template.grade,
                image_url=image_url,
                published_by=request.user,
                is_published=True,
                published_at=date.today()
            )
            
            # 更新模板使用次数
            template.usage_count += 1
            template.save()
            
            return Response({
                'code': 200,
                'msg': '应用模板成功',
                'data': {
                    'image_url': image_url,
                    'week_start_date': week_start_date.isoformat()
                }
            })
            
    except ValueError:
        return Response({
            'code': 400,
            'error_msg': '日期格式错误'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'应用模板失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def mark_lesson_completed(request):
    """
    标记课程完成接口
    POST /api/web/lesson/mark-completed/
    """
    lesson_id = request.data.get('lesson_id')
    completion_notes = request.data.get('completion_notes', '')
    
    if not lesson_id:
        return Response({
            'code': 400,
            'error_msg': '课程ID不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        lesson_plan = get_object_or_404(
            LessonPlan, 
            id=lesson_id, 
            school=request.user.school,
            is_active=True
        )
        
        # 验证权限：只能标记自己授课的课程
        if lesson_plan.teacher != request.user:
            return Response({
                'code': 403,
                'error_msg': '只能标记自己授课的课程'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 标记完成
        lesson_plan.is_completed = True
        lesson_plan.completion_notes = completion_notes
        lesson_plan.save()
        
        return Response({
            'code': 200,
            'msg': '标记完成成功'
        })
        
    except LessonPlan.DoesNotExist:
        return Response({
            'code': 404,
            'error_msg': '课程不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_teaching_summary(request):
    """
    获取教学汇总接口
    GET /api/web/lesson/teaching-summary/
    """
    week_start_date_str = request.GET.get('week_start_date')
    
    try:
        if week_start_date_str:
            week_start_date = date.fromisoformat(week_start_date_str)
        else:
            # 默认本周
            today = date.today()
            week_start_date = today - timedelta(days=today.weekday())
        
        # 获取指定周的教学计划统计
        lesson_plans = LessonPlan.objects.filter(
            week_start_date=week_start_date,
            school=request.user.school,
            is_active=True
        )
        
        # 计算汇总数据
        total_lessons = lesson_plans.count()
        completed_lessons = lesson_plans.filter(is_completed=True).count()
        
        # 计算总教学时长（小时）
        total_minutes = lesson_plans.aggregate(total=Sum('duration_minutes'))['total'] or 0
        total_teaching_hours = round(total_minutes / 60, 1)
        
        # 计算平均评分
        avg_rating = LessonEvaluation.objects.filter(
            lesson_plan__week_start_date=week_start_date,
            lesson_plan__school=request.user.school,
            is_active=True
        ).aggregate(avg=Avg('rating'))['avg'] or 0
        
        # 计算出勤率（简化版）
        total_attendance = LessonAttendance.objects.filter(
            lesson_plan__week_start_date=week_start_date,
            lesson_plan__school=request.user.school
        ).count()

        present_attendance = LessonAttendance.objects.filter(
            lesson_plan__week_start_date=week_start_date,
            lesson_plan__school=request.user.school,
            attendance_status='present'
        ).count()
        
        attendance_rate = round((present_attendance / total_attendance * 100), 1) if total_attendance > 0 else 0
        
        summary_data = {
            'week_start_date': week_start_date,
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'total_teaching_hours': total_teaching_hours,
            'average_rating': round(avg_rating, 1),
            'attendance_rate': attendance_rate
        }
        
        serializer = TeachingSummarySerializer(summary_data)
        
        return Response({
            'code': 200,
            'data': serializer.data
        })
        
    except ValueError:
        return Response({
            'code': 400,
            'error_msg': '日期格式错误'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'获取教学汇总失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def generate_lesson_plan_image(lesson_plans, week_start_date, grade):
    """
    生成教学计划图片（模拟实现）
    在实际项目中，这里可以使用PIL、matplotlib或reportlab等库生成图片
    """
    # 模拟生成图片URL
    import hashlib
    date_hash = hashlib.md5(week_start_date.isoformat().encode()).hexdigest()[:8]
    grade_hash = hashlib.md5(grade.name.encode()).hexdigest()[:4]
    return f"http://example.com/lesson_plan_{date_hash}_{grade_hash}.jpg"