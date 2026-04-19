from rest_framework import serializers
from .models import Grade, Class, ClassStudentRelation

class GradeSerializer(serializers.ModelSerializer):
    """年级序列化器"""
    class Meta:
        model = Grade
        fields = ['id', 'name', 'display_name', 'display_order']
        read_only_fields = ['id', 'display_name']

class ClassCreateSerializer(serializers.Serializer):
    """创建班级序列化器"""
    class_name = serializers.CharField(max_length=50, required=True)
    grade = serializers.ChoiceField(choices=[grade[0] for grade in Grade.GRADE_CHOICES], required=True)
    
    def validate_class_name(self, value):
        if len(value.strip()) == 0:
            raise serializers.ValidationError("班级名称不能为空")
        return value.strip()
    
    def validate_grade(self, value):
        try:
            grade = Grade.objects.get(name=value)
            return grade
        except Grade.DoesNotExist:
            raise serializers.ValidationError("无效的年级")

class ClassUpdateSerializer(serializers.Serializer):
    """修改班级序列化器"""
    class_id = serializers.UUIDField(required=True)
    class_name = serializers.CharField(max_length=50, required=False)
    grade = serializers.ChoiceField(
        choices=[grade[0] for grade in Grade.GRADE_CHOICES], 
        required=False
    )
    
    def validate_class_id(self, value):
        try:
            class_obj = Class.objects.get(id=value)
            return class_obj
        except Class.DoesNotExist:
            raise serializers.ValidationError("班级不存在")
    
    def validate_class_name(self, value):
        if value and len(value.strip()) == 0:
            raise serializers.ValidationError("班级名称不能为空")
        return value.strip() if value else None
    
    def validate_grade(self, value):
        if value:
            try:
                grade = Grade.objects.get(name=value)
                return grade
            except Grade.DoesNotExist:
                raise serializers.ValidationError("无效的年级")
        return None
    
    def validate(self, data):
        class_obj = data.get('class_id')
        class_name = data.get('class_name')
        
        if class_name and class_obj:
            # 检查同一幼儿园内班级名称是否重复（排除自己）
            if Class.objects.filter(
                school=class_obj.school, 
                class_name=class_name
            ).exclude(id=class_obj.id).exists():
                raise serializers.ValidationError("该班级名称已存在")
        
        return data

class ClassDetailSerializer(serializers.ModelSerializer):
    """班级详情序列化器"""
    grade_name = serializers.CharField(source='grade.display_name', read_only=True)
    student_count = serializers.IntegerField(read_only=True)
    teacher_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Class
        fields = [
            'id', 'class_name', 'grade', 'grade_name', 'school', 
            'display_order', 'is_active', 'student_count', 'teacher_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'school', 'created_at', 'updated_at']

class ClassListSerializer(serializers.ModelSerializer):
    """班级列表序列化器"""
    grade_name = serializers.CharField(source='grade.display_name', read_only=True)
    student_count = serializers.IntegerField(read_only=True)
    teacher_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Class
        fields = [
            'id', 'class_name', 'grade_name', 'student_count', 
            'teacher_count', 'is_active', 'created_at'
        ]

class ClassStudentRelationSerializer(serializers.ModelSerializer):
    """班级学生关系序列化器"""
    student_name = serializers.CharField(source='student_user.name', read_only=True)
    student_phone = serializers.CharField(source='student_user.phone', read_only=True)
    child_name = serializers.CharField(source='student_user.child_name', read_only=True)
    
    class Meta:
        model = ClassStudentRelation
        fields = [
            'id', 'class_rel', 'student_user', 'student_name', 
            'student_phone', 'child_name', 'join_date', 'is_active'
        ]