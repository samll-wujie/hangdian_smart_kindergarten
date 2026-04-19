from django.contrib import admin
from .models import LessonPlan, LessonPlanImage, LessonTemplate, LessonAttendance, LessonEvaluation

@admin.register(LessonPlan)
class LessonPlanAdmin(admin.ModelAdmin):
    list_display = ['week_start_date', 'weekday', 'course_name', 'grade', 'teacher', 'start_time', 'is_completed']
    list_filter = ['week_start_date', 'weekday', 'course_type', 'grade', 'teacher', 'is_completed', 'created_at']
    search_fields = ['course_name', 'description', 'objectives']
    readonly_fields = ['week_number', 'duration_minutes', 'created_at', 'updated_at']
    list_select_related = ['school', 'grade', 'class_rel', 'teacher', 'created_by']
    date_hierarchy = 'week_start_date'

@admin.register(LessonPlanImage)
class LessonPlanImageAdmin(admin.ModelAdmin):
    list_display = ['week_start_date', 'school', 'grade', 'is_published', 'published_at']
    list_filter = ['week_start_date', 'school', 'grade', 'is_published', 'published_at']
    readonly_fields = ['created_at', 'updated_at']
    list_select_related = ['school', 'grade', 'published_by']

@admin.register(LessonTemplate)
class LessonTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'school', 'grade', 'created_by', 'usage_count', 'created_at']
    list_filter = ['school', 'grade', 'created_by', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['usage_count', 'created_at', 'updated_at']
    list_select_related = ['school', 'grade', 'created_by']

@admin.register(LessonAttendance)
class LessonAttendanceAdmin(admin.ModelAdmin):
    list_display = ['lesson_plan', 'student', 'attendance_status', 'check_in_time', 'recorded_by']
    list_filter = ['attendance_status', 'lesson_plan__week_start_date', 'created_at']
    search_fields = ['student__name', 'lesson_plan__course_name']
    readonly_fields = ['created_at', 'updated_at']
    list_select_related = ['lesson_plan', 'student', 'recorded_by']

@admin.register(LessonEvaluation)
class LessonEvaluationAdmin(admin.ModelAdmin):
    list_display = ['lesson_plan', 'evaluator', 'rating', 'evaluation_date']
    list_filter = ['rating', 'evaluation_date', 'created_at']
    search_fields = ['lesson_plan__course_name', 'evaluation_text']
    readonly_fields = ['created_at', 'updated_at']
    list_select_related = ['lesson_plan', 'evaluator']