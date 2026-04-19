from rest_framework import serializers
from .models import LessonPlan, LessonPlanImage, LessonTemplate, LessonAttendance, LessonEvaluation
from datetime import date, timedelta

class LessonItemSerializer(serializers.Serializer):
    """教学计划项序列化器"""
    course = serializers.CharField(max_length=100, required=True)
    time = serializers.TimeField(required=True)
    week_day = serializers.ChoiceField(choices=LessonPlan.WEEKDAY_CHOICES, required=True)
    grade = serializers.CharField(required=True)
    course_type = serializers.ChoiceField(choices=LessonPlan.COURSE_TYPE_CHOICES, required=True)
    description = serializers.CharField(required=False, allow_blank=True)
    objectives = serializers.CharField(required=False, allow_blank=True)
    materials = serializers.CharField(required=False, allow_blank=True)
    duration_minutes = serializers.IntegerField(required=False, min_value=5, max_value=480)

class LessonPlanCreateSerializer(serializers.Serializer):
    """创建教学计划序列化器"""
    week_start_date = serializers.DateField(required=True)
    lesson_data = serializers.ListField(
        child=LessonItemSerializer(),
        required=True,
        min_length=1
    )
    grade = serializers.CharField(required=True)
    class_rel = serializers.CharField(required=False, allow_null=True)
    
    def validate_week_start_date(self, value):
        # 确保是周一
        if value.weekday() != 0:  # 0代表周一
            raise serializers.ValidationError("周开始日期必须是周一")
        
        # 不能创建过去超过一周的教学计划
        if value < date.today() - timedelta(days=7):
            raise serializers.ValidationError("不能创建过于过去的教学计划")
        
        return value
    
    def validate_lesson_data(self, value):
        # 检查时间冲突
        time_slots = {}
        for item in value:
            weekday = item.get('week_day')
            time_slot = item.get('time')
            key = f"{weekday}_{time_slot}"
            
            if key in time_slots:
                raise serializers.ValidationError(f"时间冲突: {weekday} {time_slot}")
            time_slots[key] = True
        
        return value

class LessonPlanUpdateSerializer(serializers.Serializer):
    """修改教学计划序列化器"""
    week_start_date = serializers.DateField(required=True)
    lesson_data = serializers.ListField(
        child=LessonItemSerializer(),
        required=True,
        min_length=1
    )
    
    def validate_week_start_date(self, value):
        if value.weekday() != 0:
            raise serializers.ValidationError("周开始日期必须是周一")
        return value

class LessonPlanImageSerializer(serializers.ModelSerializer):
    """教学计划图片序列化器"""
    grade_name = serializers.CharField(source='grade.display_name', read_only=True)
    
    class Meta:
        model = LessonPlanImage
        fields = ['id', 'week_start_date', 'grade', 'grade_name', 'image_url', 
                 'image_width', 'image_height', 'is_published', 'published_at', 'created_at']
        read_only_fields = ['id', 'created_at']

class LessonPlanDetailSerializer(serializers.ModelSerializer):
    """教学计划详情序列化器"""
    weekday_display = serializers.CharField(source='get_weekday_display', read_only=True)
    course_type_display = serializers.CharField(source='get_course_type_display', read_only=True)
    grade_name = serializers.CharField(source='grade.display_name', read_only=True)
    class_name = serializers.CharField(source='class_rel.class_name', read_only=True, allow_null=True)
    teacher_name = serializers.CharField(source='teacher.name', read_only=True)

    class Meta:
        model = LessonPlan
        fields = [
            'id', 'course_name', 'course_type', 'course_type_display', 'description',
            'objectives', 'materials', 'weekday', 'weekday_display', 'start_time',
            'end_time', 'duration_minutes', 'grade', 'grade_name', 'class_rel',
            'class_name', 'teacher', 'teacher_name', 'week_start_date', 'week_end_date',
            'week_number', 'is_completed', 'completed_at', 'completion_notes',
            'created_at'
        ]

class WeeklyLessonPlanSerializer(serializers.Serializer):
    """周教学计划序列化器"""
    week_start_date = serializers.DateField()
    week_end_date = serializers.DateField()
    week_number = serializers.IntegerField()
    monday = serializers.ListField(child=LessonPlanDetailSerializer(), required=False)
    tuesday = serializers.ListField(child=LessonPlanDetailSerializer(), required=False)
    wednesday = serializers.ListField(child=LessonPlanDetailSerializer(), required=False)
    thursday = serializers.ListField(child=LessonPlanDetailSerializer(), required=False)
    friday = serializers.ListField(child=LessonPlanDetailSerializer(), required=False)
    saturday = serializers.ListField(child=LessonPlanDetailSerializer(), required=False)
    sunday = serializers.ListField(child=LessonPlanDetailSerializer(), required=False)
    
    def to_representation(self, instance):
        """将教学计划按星期分组"""
        representation = {
            'week_start_date': instance['week_start_date'],
            'week_end_date': instance['week_end_date'],
            'week_number': instance['week_number'],
            'monday': [],
            'tuesday': [],
            'wednesday': [],
            'thursday': [],
            'friday': [],
            'saturday': [],
            'sunday': []
        }
    
        for lesson_plan in instance['lesson_plans']:
            weekday = lesson_plan.weekday
            if weekday in representation:
                representation[weekday].append(LessonPlanDetailSerializer(lesson_plan).data)
        
        return representation

class LessonTemplateSerializer(serializers.ModelSerializer):
    """教学计划模板序列化器"""
    created_by_name = serializers.CharField(source='created_by.name', read_only=True)
    grade_name = serializers.CharField(source='grade.display_name', read_only=True)
    
    class Meta:
        model = LessonTemplate
        fields = [
            'id', 'name', 'description', 'template_data', 'grade', 'grade_name',
            'created_by', 'created_by_name', 'usage_count', 'created_at'
        ]
        read_only_fields = ['id', 'created_by', 'usage_count', 'created_at']

class LessonAttendanceSerializer(serializers.ModelSerializer):
    """课程考勤序列化器"""
    student_name = serializers.CharField(source='student.name', read_only=True)
    recorded_by_name = serializers.CharField(source='recorded_by.name', read_only=True)
    attendance_status_display = serializers.CharField(source='get_attendance_status_display', read_only=True)
    
    class Meta:
        model = LessonAttendance
        fields = [
            'id', 'lesson_plan', 'student', 'student_name', 'attendance_status',
            'attendance_status_display', 'check_in_time', 'check_out_time', 'notes',
            'recorded_by', 'recorded_by_name', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class LessonEvaluationSerializer(serializers.ModelSerializer):
    """教学评价序列化器"""
    evaluator_name = serializers.CharField(source='evaluator.name', read_only=True)
    course_name = serializers.CharField(source='lesson_plan.course_name', read_only=True)
    
    class Meta:
        model = LessonEvaluation
        fields = [
            'id', 'lesson_plan', 'course_name', 'evaluation_text', 'rating',
            'preparation_score', 'implementation_score', 'student_engagement_score',
            'evaluator', 'evaluator_name', 'evaluation_date', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class TeachingSummarySerializer(serializers.Serializer):
    """教学汇总序列化器"""
    week_start_date = serializers.DateField()
    total_lessons = serializers.IntegerField()
    completed_lessons = serializers.IntegerField()
    total_teaching_hours = serializers.FloatField()
    average_rating = serializers.FloatField()
    attendance_rate = serializers.FloatField()
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        
        # 添加教学评价
        rating = representation['average_rating']
        if rating >= 4.5:
            representation['teaching_evaluation'] = '优秀'
        elif rating >= 4.0:
            representation['teaching_evaluation'] = '良好'
        elif rating >= 3.0:
            representation['teaching_evaluation'] = '合格'
        else:
            representation['teaching_evaluation'] = '需改进'
        
        return representation