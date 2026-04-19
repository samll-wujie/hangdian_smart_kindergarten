from django.core.management.base import BaseCommand
from apps.classes.models import Grade

class Command(BaseCommand):
    help = '初始化年级数据'

    def handle(self, *args, **options):
        grades_data = [
            {'name': 'nursery', 'display_order': 1},
            {'name': 'small', 'display_order': 2},
            {'name': 'middle', 'display_order': 3},
            {'name': 'large', 'display_order': 4},
        ]
        
        created_count = 0
        for grade_data in grades_data:
            grade, created = Grade.objects.get_or_create(
                name=grade_data['name'],
                defaults={'display_order': grade_data['display_order']}
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'成功创建年级: {grade.display_name}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'年级初始化完成，共创建 {created_count} 个年级')
        )