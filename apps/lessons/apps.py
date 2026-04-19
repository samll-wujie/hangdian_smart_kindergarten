from django.apps import AppConfig


# class LessonsConfig(AppConfig):
#     default_auto_field = 'django.db.models.BigAutoField'
#     name = 'lessons'

class LessonsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.lessons'
    verbose_name = '教学计划管理'