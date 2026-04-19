from django.core.management.base import BaseCommand
from apps.users.models import User, School
from apps.classes.models import Class
import random
import uuid

# 姓名列表
FIRST_NAMES = ['张', '李', '王', '刘', '陈', '杨', '赵', '黄', '周', '吴', '徐', '孙', '胡', '朱', '高']
LAST_NAMES = ['伟', '芳', '秀英', '娜', '敏', '静', '丽', '强', '磊', '军', '洋', '勇', '艳', '杰', '涛']
CHILD_NAMES = ['梓轩', '梓涵', '俊杰', '宇轩', '雨涵', '博文', '浩宇', '一诺', '欣怡', '子轩', '雨泽', '佳怡', '子涵', '可欣', '雨桐']

# 教职工角色
STAFF_ROLES = ['principal', 'head_teacher', 'assistant_teacher']

# 家长角色
PARENT_ROLES = ['mother', 'father', 'grandpa', 'grandma', 'grandpa_m', 'grandma_m', 'brother', 'sister']

class Command(BaseCommand):
    help = '生成测试用户数据（15条教职工，15条家长）'

    def generate_phone(self):
        """生成11位随机手机号"""
        prefix = ['130', '131', '132', '133', '134', '135', '136', '137', '138', '139',
                  '150', '151', '152', '153', '155', '156', '157', '158', '159',
                  '180', '181', '182', '183', '184', '185', '186', '187', '188', '189']
        return random.choice(prefix) + ''.join(random.sample('0123456789', 8))

    def generate_name(self):
        """生成随机姓名"""
        return random.choice(FIRST_NAMES) + random.choice(LAST_NAMES)

    def handle(self, *args, **options):
        # 获取第一个幼儿园
        try:
            school = School.objects.first()
            if not school:
                self.stdout.write(self.style.ERROR('没有找到幼儿园数据，请先创建幼儿园'))
                return
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'获取幼儿园数据失败: {e}'))
            return

        # 获取所有班级
        classes = list(Class.objects.filter(school=school))
        if not classes:
            self.stdout.write(self.style.WARNING('没有找到班级数据，用户将不关联班级'))

        # 生成教职工数据
        staff_count = 0
        while staff_count < 15:
            try:
                phone = self.generate_phone()
                name = self.generate_name()
                role = random.choice(STAFF_ROLES)
                class_rel = random.choice(classes) if classes else None
                
                # 避免手机号重复
                if User.objects.filter(phone=phone).exists():
                    continue
                
                user = User.objects.create_user(
                    phone=phone,
                    password='123456',
                    name=name,
                    user_type='staff',
                    role=role,
                    school=school,
                    class_rel=class_rel,
                    is_staff=True
                )
                
                staff_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'成功创建教职工: {name} ({user.get_role_display_name()})')
                )
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'创建教职工失败: {e}'))
                continue

        # 生成家长数据
        parent_count = 0
        while parent_count < 15:
            try:
                phone = self.generate_phone()
                name = self.generate_name()
                role = random.choice(PARENT_ROLES)
                child_name = random.choice(CHILD_NAMES)
                class_rel = random.choice(classes) if classes else None
                
                # 避免手机号重复
                if User.objects.filter(phone=phone).exists():
                    continue
                
                user = User.objects.create_user(
                    phone=phone,
                    password='123456',
                    name=name,
                    user_type='parent',
                    role=role,
                    school=school,
                    class_rel=class_rel,
                    child_name=child_name
                )
                
                parent_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'成功创建家长: {name} ({child_name}{user.get_role_display_name()})')
                )
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'创建家长失败: {e}'))
                continue

        self.stdout.write(
            self.style.SUCCESS(f'测试用户数据生成完成，共创建 {staff_count} 条教职工数据和 {parent_count} 条家长数据')
        )
