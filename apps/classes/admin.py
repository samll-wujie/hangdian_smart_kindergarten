from django.contrib import admin
from .models import Grade, Class, ClassStudentRelation

@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ['name', 'display_name', 'display_order', 'created_at']
    list_display_links = ['name', 'display_name']
    readonly_fields = ['created_at']
    ordering = ['display_order']

@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ['class_name', 'grade', 'school', 'student_count', 'teacher_count', 'is_active']
    list_filter = ['grade', 'school', 'is_active', 'created_at']
    search_fields = ['class_name', 'school__name']
    readonly_fields = ['created_at', 'updated_at', 'student_count', 'teacher_count']
    list_select_related = ['grade', 'school']
    
    def student_count(self, obj):
        return obj.student_count
    student_count.short_description = '学生数量'
    
    def teacher_count(self, obj):
        return obj.teacher_count
    teacher_count.short_description = '教师数量'

@admin.register(ClassStudentRelation)
class ClassStudentRelationAdmin(admin.ModelAdmin):
    list_display = ['class_rel', 'student_user', 'join_date', 'is_active']
    list_filter = ['class_rel__grade', 'class_rel__school', 'is_active', 'join_date']
    search_fields = ['student_user__name', 'class_rel__class_name']
    readonly_fields = ['created_at']
    list_select_related = ['class_rel', 'student_user']
