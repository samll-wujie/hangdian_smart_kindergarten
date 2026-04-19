from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, School

@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'created_at']
    search_fields = ['name', 'address']
    list_filter = ['created_at']

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['phone', 'name', 'user_type', 'role', 'school', 'is_active', 'created_at']
    list_filter = ['user_type', 'role', 'school', 'is_active', 'created_at']
    search_fields = ['phone', 'name', 'child_name']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('phone', 'password')}),
        ('个人信息', {'fields': ('name', 'avatar_url', 'user_type', 'role')}),
        ('关联信息', {'fields': ('school', 'class_rel', 'child_name')}),
        ('权限信息', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('重要日期', {'fields': ('last_login', 'created_at', 'updated_at')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone', 'name', 'password1', 'password2', 'user_type', 'role', 'school'),
        }),
    )
    
    readonly_fields = ['last_login', 'created_at', 'updated_at']