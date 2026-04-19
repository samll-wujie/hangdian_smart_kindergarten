from django.apps import AppConfig


# class FoodConfig(AppConfig):
#     default_auto_field = 'django.db.models.BigAutoField'
#     name = 'food'


class FoodConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.food'
    verbose_name = '食谱管理'