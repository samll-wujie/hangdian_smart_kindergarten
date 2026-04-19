from rest_framework import permissions

class IsPrincipalOrTeacher(permissions.BasePermission):
    """
    园长或教师权限
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # 检查用户类型和角色
        if request.user.user_type == 'staff':
            return request.user.role in ['principal', 'head_teacher', 'assistant_teacher']
        return False

class IsPrincipalOnly(permissions.BasePermission):
    """
    仅园长权限
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        return request.user.user_type == 'staff' and request.user.role == 'principal'

class IsParentOnly(permissions.BasePermission):
    """
    仅家长权限
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        return request.user.user_type == 'parent'