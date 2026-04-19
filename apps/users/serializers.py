# 请求/响应数据格式化

from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, School

class UserRegisterSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20, required=True)
    password = serializers.CharField(max_length=128, required=True, write_only=True)
    school_name = serializers.CharField(max_length=200, required=True)
    school_address = serializers.CharField(required=True)
    teacher_name = serializers.CharField(max_length=100, required=True)

    def validate_phone(self, value):
        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("该手机号已被注册")
        return value

    def validate_password(self, value):
        if len(value) < 6:
            raise serializers.ValidationError("密码长度不能少于6位")
        return value

class UserLoginSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=20, required=True)
    password = serializers.CharField(max_length=128, required=True, write_only=True)

    def validate(self, data):
        phone = data.get('phone')
        password = data.get('password')
        
        if not phone or not password:
            raise serializers.ValidationError("手机号和密码不能为空")
        
        return data
    
class UserCreateSerializer(serializers.Serializer):
    user_type = serializers.ChoiceField(choices=User.USER_TYPE_CHOICES, required=True)
    name = serializers.CharField(max_length=100, required=True)
    phone = serializers.CharField(max_length=20, required=True)
    role = serializers.CharField(max_length=20, required=True)
    avatar = serializers.ImageField(required=False, allow_null=True)
    class_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    child_name = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate_phone(self, value):
        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("该手机号已被使用")
        return value

    def validate(self, data):
        user_type = data.get('user_type')
        role = data.get('role')
        
        # 验证教职工角色
        if user_type == 'staff' and role not in [role[0] for role in User.STAFF_ROLE_CHOICES]:
            raise serializers.ValidationError("无效的教职工角色")
        
        # 验证家长角色
        if user_type == 'parent' and role not in [role[0] for role in User.PARENT_ROLE_CHOICES]:
            raise serializers.ValidationError("无效的家长角色")
        
        # 家长必须填写幼儿姓名
        if user_type == 'parent' and not data.get('child_name'):
            raise serializers.ValidationError("家长用户必须填写幼儿姓名")
        
        return data
    
class UserUpdateSerializer(serializers.Serializer):
    user_id = serializers.UUIDField(required=True)
    name = serializers.CharField(max_length=100, required=False)
    phone = serializers.CharField(max_length=20, required=False)
    avatar = serializers.ImageField(required=False, allow_null=True, use_url=True)
    class_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    child_name = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate_user_id(self, value):
        if not User.objects.filter(id=value).exists():
            raise serializers.ValidationError("用户不存在")
        return value

    def validate_phone(self, value):
        if self.initial_data.get('phone'):
            user_id = self.initial_data.get('user_id')
            if User.objects.filter(phone=value).exclude(id=user_id).exists():
                raise serializers.ValidationError("该手机号已被其他用户使用")
        return value

class UserProfileSerializer(serializers.ModelSerializer):
    role_display = serializers.SerializerMethodField()
    class_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'name', 'phone', 'role', 'role_display', 'avatar_url', 
                 'user_type', 'class_name', 'child_name', 'created_at']

    def get_role_display(self, obj):
        return obj.get_role_display_name()

    def get_class_name(self, obj):
        return obj.class_rel.class_name if obj.class_rel else ''   