from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import Q
from datetime import date, timedelta
import json

from .models import FoodMenu, FoodMenuImage, FoodTemplate, FoodAllergyInfo
from .serializers import (
    FoodMenuCreateSerializer, FoodMenuUpdateSerializer, FoodMenuImageSerializer,
    DailyFoodMenuSerializer, FoodTemplateSerializer, FoodAllergyInfoSerializer,
    NutritionSummarySerializer
)
from apps.users.permissions import IsPrincipalOrTeacher
from apps.classes.models import Grade, Class

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def publish_food_menu(request):
    """
    发布今日食谱接口
    POST /api/web/food/publish/
    """
    serializer = FoodMenuCreateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            with transaction.atomic():
                menu_date = serializer.validated_data['menu_date']
                food_items = serializer.validated_data['food_items']
                grade_name = serializer.validated_data.get('grade')
                class_name = serializer.validated_data.get('class_rel')
                
                # 检查是否已存在今日食谱
                if FoodMenu.objects.filter(
                    menu_date=menu_date,
                    school=request.user.school,
                    is_active=True
                ).exists():
                    return Response({
                        'code': 400,
                        'error_msg': '该日期食谱已存在，请使用修改功能'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                # 获取年级和班级对象
                grade = None
                class_rel = None

                if grade_name:
                    try:
                        grade = Grade.objects.get(name=grade_name, is_active=True)
                    except Grade.DoesNotExist:
                        return Response({
                            'code': 400,
                            'error_msg': '无效的年级'
                        }, status=status.HTTP_400_BAD_REQUEST)
                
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
                
                # 创建食谱项
                created_items = []
                for item_data in food_items:
                    food_menu = FoodMenu.objects.create(
                        menu_date=menu_date,
                        school=request.user.school,
                        created_by=request.user,
                        grade=grade,
                        class_rel=class_rel,
                        **item_data
                    )
                    created_items.append(food_menu)
                
                # 生成食谱图片（模拟）
                image_url = generate_food_menu_image(created_items, menu_date)

                # 保存食谱图片记录
                food_menu_image, created = FoodMenuImage.objects.update_or_create(
                    menu_date=menu_date,
                    school=request.user.school,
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
                        'menu_date': menu_date.isoformat(),
                        'item_count': len(created_items)
                    }
                })
                
        except Exception as e:
            return Response({
                'code': 500,
                'error_msg': f'发布食谱失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response({
        'code': 400,
        'error_msg': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def update_food_menu(request):
    """
    修改/删除食谱接口
    POST /api/web/food/update/
    """
    menu_date_str = request.data.get('menu_date')
    food_items = request.data.get('food_items', [])
    action = request.data.get('action', 'update')  # update or delete
    
    if not menu_date_str:
        return Response({
            'code': 400,
            'error_msg': '食谱日期不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        menu_date = date.fromisoformat(menu_date_str)
        
        with transaction.atomic():
            # 获取指定日期的食谱
            food_menus = FoodMenu.objects.filter(
                menu_date=menu_date,
                school=request.user.school,
                is_active=True
            )
            
            if not food_menus.exists():
                return Response({
                    'code': 404,
                    'error_msg': '该日期食谱不存在'
                }, status=status.HTTP_404_NOT_FOUND)
            
            if action == 'delete':
                # 软删除食谱
                food_menus.update(is_active=False)
                
                # 更新食谱图片状态
                FoodMenuImage.objects.filter(
                    menu_date=menu_date,
                    school=request.user.school
                ).update(is_published=False)
                
                return Response({
                    'code': 200,
                    'msg': '删除成功'
                })
            
            else:  # update
                # 删除原有食谱项
                food_menus.update(is_active=False)
                
                # 创建新的食谱项
                created_items = []
                for item_data in food_items:
                    food_menu = FoodMenu.objects.create(
                        menu_date=menu_date,
                        school=request.user.school,
                        created_by=request.user,
                        **item_data
                    )
                    created_items.append(food_menu)
                
                # 更新食谱图片
                image_url = generate_food_menu_image(created_items, menu_date)
                FoodMenuImage.objects.filter(
                    menu_date=menu_date,
                    school=request.user.school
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
                        'menu_date': menu_date.isoformat()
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
            'error_msg': f'操作失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_today_food_menu(request):
    """
    获取今日食谱接口
    GET /api/web/food/today/
    """
    try:
        today = date.today()
        
        # 获取今日食谱
        food_menus = FoodMenu.objects.filter(
            menu_date=today,
            school=request.user.school,
            is_active=True
        ).select_related('grade', 'class_rel').order_by('meal_type')
        
        if not food_menus.exists():
            return Response({
                'code': 404,
                'error_msg': '今日食谱未发布'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 获取食谱图片
        try:
            food_menu_image = FoodMenuImage.objects.get(
                menu_date=today,
                school=request.user.school,
                is_published=True
            )
            image_data = FoodMenuImageSerializer(food_menu_image).data
        except FoodMenuImage.DoesNotExist:
            image_data = None
        
        # 按餐次类型组织数据
        daily_data = {
            'menu_date': today,
            'food_menus': food_menus
        }
        serializer = DailyFoodMenuSerializer(daily_data)
        
        return Response({
            'code': 200,
            'data': {
                'menu_info': serializer.data,
                'image_info': image_data
            }
        })
        
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'获取食谱失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_food_menu_by_date(request):
    """
    根据日期获取食谱接口
    GET /api/web/food/date/
    """
    date_str = request.GET.get('date')
    
    if not date_str:
        return Response({
            'code': 400,
            'error_msg': '日期参数不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        target_date = date.fromisoformat(date_str)
        
        # 获取指定日期食谱
        food_menus = FoodMenu.objects.filter(
            menu_date=target_date,
            school=request.user.school,
            is_active=True
        ).select_related('grade', 'class_rel').order_by('meal_type')
        
        if not food_menus.exists():
            return Response({
                'code': 404,
                'error_msg': '该日期食谱不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 获取食谱图片
        try:
            food_menu_image = FoodMenuImage.objects.get(
                menu_date=target_date,
                school=request.user.school
            )
            image_data = FoodMenuImageSerializer(food_menu_image).data
        except FoodMenuImage.DoesNotExist:
            image_data = None
        
        # 组织数据
        daily_data = {
            'menu_date': target_date,
            'food_menus': food_menus
        }
        serializer = DailyFoodMenuSerializer(daily_data)
        
        return Response({
            'code': 200,
            'data': {
                'menu_info': serializer.data,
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
            'error_msg': f'获取食谱失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_food_menu_week(request):
    """
    获取一周食谱接口
    GET /api/web/food/week/
    """
    try:
        # 获取本周开始日期（周一）
        today = date.today()
        start_date = today - timedelta(days=today.weekday())
        end_date = start_date + timedelta(days=6)
        
        # 获取本周食谱
        food_menus = FoodMenu.objects.filter(
            menu_date__range=[start_date, end_date],
            school=request.user.school,
            is_active=True
        ).select_related('grade', 'class_rel').order_by('menu_date', 'meal_type')
        
        # 按日期组织数据
        week_menus = {}
        current_date = start_date
        while current_date <= end_date:
            day_menus = food_menus.filter(menu_date=current_date)
            if day_menus.exists():
                daily_data = {
                    'menu_date': current_date,
                    'food_menus': day_menus
                }
                serializer = DailyFoodMenuSerializer(daily_data)
                week_menus[current_date.isoformat()] = serializer.data
            else:
                week_menus[current_date.isoformat()] = {
                    'menu_date': current_date.isoformat(),
                    'breakfast': [], 'morning_snack': [], 'lunch': [],
                    'afternoon_snack': [], 'dinner': []
                }
            current_date += timedelta(days=1)
        
        return Response({
            'code': 200,
            'data': {
                'week_start': start_date.isoformat(),
                'week_end': end_date.isoformat(),
                'menus': week_menus
            }
        })
        
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'获取周食谱失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def create_food_template(request):
    """
    创建食谱模板接口
    POST /api/web/food/template/create/
    """
    name = request.data.get('name')
    description = request.data.get('description', '')
    template_data = request.data.get('template_data')
    
    if not name or not template_data:
        return Response({
            'code': 400,
            'error_msg': '模板名称和数据不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # 验证模板数据格式
        if not isinstance(template_data, list):
            return Response({
                'code': 400,
                'error_msg': '模板数据格式错误'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        template = FoodTemplate.objects.create(
            name=name,
            description=description,
            template_data=template_data,
            school=request.user.school,
            created_by=request.user
        )
        
        return Response({
            'code': 200,
            'msg': '创建成功',
            'data': {
                'template_id': str(template.id)
            }
        })
        
    except Exception as e:
        return Response({
            'code': 500,
            'error_msg': f'创建模板失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
@api_view(['GET'])
@permission_classes([IsAuthenticated, IsPrincipalOrTeacher])
def get_food_templates(request):
    """
    获取食谱模板列表接口
    GET /api/web/food/templates/
    """
    try:
        templates = FoodTemplate.objects.filter(
            school=request.user.school,
            is_active=True
        ).order_by('-usage_count', '-created_at')
        
        serializer = FoodTemplateSerializer(templates, many=True)
        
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
def apply_food_template(request):
    """
    应用食谱模板接口
    POST /api/web/food/template/apply/
    """
    template_id = request.data.get('template_id')
    menu_date = request.data.get('menu_date')
    
    if not template_id or not menu_date:
        return Response({
            'code': 400,
            'error_msg': '模板ID和日期不能为空'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        target_date = date.fromisoformat(menu_date)
        template = get_object_or_404(
            FoodTemplate, 
            id=template_id, 
            school=request.user.school,
            is_active=True
        )

        with transaction.atomic():
            # 检查是否已存在食谱
            if FoodMenu.objects.filter(
                menu_date=target_date,
                school=request.user.school,
                is_active=True
            ).exists():
                return Response({
                    'code': 400,
                    'error_msg': '该日期食谱已存在'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 应用模板创建食谱
            created_items = []
            for item_data in template.template_data:
                food_menu = FoodMenu.objects.create(
                    menu_date=target_date,
                    school=request.user.school,
                    created_by=request.user,
                    **item_data
                )
                created_items.append(food_menu)
            
            # 生成图片
            image_url = generate_food_menu_image(created_items, target_date)
            FoodMenuImage.objects.create(
                menu_date=target_date,
                school=request.user.school,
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
                    'menu_date': target_date.isoformat()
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
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_nutrition_summary(request):
    """
    获取营养汇总接口
    GET /api/web/food/nutrition/summary/
    """
    date_str = request.GET.get('date', date.today().isoformat())
    
    try:
        target_date = date.fromisoformat(date_str)
        
        # 获取指定日期的食谱营养信息
        food_menus = FoodMenu.objects.filter(
            menu_date=target_date,
            school=request.user.school,
            is_active=True
        ).exclude(calories__isnull=True)
        
        # 计算营养汇总
        total_calories = sum(menu.calories or 0 for menu in food_menus)
        total_protein = sum(menu.protein or 0 for menu in food_menus)
        total_fat = sum(menu.fat or 0 for menu in food_menus)
        total_carbohydrate = sum(menu.carbohydrate or 0 for menu in food_menus)
        
        summary_data = {
            'menu_date': target_date,
            'total_calories': total_calories,
            'total_protein': total_protein,
            'total_fat': total_fat,
            'total_carbohydrate': total_carbohydrate,
            'meal_count': food_menus.count(),
            'food_variety': food_menus.values('food_name').distinct().count()
        }
        
        serializer = NutritionSummarySerializer(summary_data)
        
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
            'error_msg': f'获取营养汇总失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
def generate_food_menu_image(food_menus, menu_date):
    """
    生成食谱图片（模拟实现）
    在实际项目中，这里可以使用PIL、matplotlib或reportlab等库生成图片
    """
    # 模拟生成图片URL
    import hashlib
    date_hash = hashlib.md5(menu_date.isoformat().encode()).hexdigest()[:8]
    return f"http://example.com/food_menu_{date_hash}.jpg"
