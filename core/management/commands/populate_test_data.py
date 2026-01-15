from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from django.utils import timezone
from decimal import Decimal
from datetime import timedelta

from core.models import (
    Dish, MenuDay, MenuItem, Payment, Subscription,
    MealServing, MealType, PaymentType, PaymentStatus,
    ServingStatus, Product, Stock, Unit
)
from users.models import StudentProfile, Allergen, Preference


class Command(BaseCommand):
    help = 'Заполнение базы данных тестовыми данными'

    def handle(self, *args, **kwargs):
        self.stdout.write('Начинаем заполнение базы данных...\n')

        # Создаём группы
        self.create_groups()

        # Создаём аллергены и предпочтения
        self.create_allergens_and_preferences()

        # Создаём пользователей
        self.create_users()

        # Создаём блюда
        self.create_dishes()

        # Создаём меню
        self.create_menu()

        # Создаём платежи и абонементы
        self.create_payments()

        # Создаём отметки о получении питания
        self.create_servings()

        # Создаём продукты и склад
        self.create_products()

        self.stdout.write(self.style.SUCCESS('\nБаза данных успешно заполнена тестовыми данными!'))

    def create_groups(self):
        self.stdout.write('Создание групп...')
        Group.objects.get_or_create(name='Повара')
        Group.objects.get_or_create(name='Администраторы')
        self.stdout.write(self.style.SUCCESS('✓ Группы созданы'))

    def create_allergens_and_preferences(self):
        self.stdout.write('Создание аллергенов и предпочтений...')

        allergens_data = [
            ('Глютен', 'gluten'),
            ('Лактоза', 'lactose'),
            ('Орехи', 'nuts'),
            ('Яйца', 'eggs'),
            ('Рыба', 'fish'),
        ]

        for name, code in allergens_data:
            Allergen.objects.get_or_create(code=code, defaults={'name': name})

        preferences_data = [
            ('Вегетарианство', 'vegetarian'),
            ('Без мяса', 'no_meat'),
            ('Без сахара', 'no_sugar'),
        ]

        for name, code in preferences_data:
            Preference.objects.get_or_create(code=code, defaults={'name': name})

        self.stdout.write(self.style.SUCCESS('✓ Аллергены и предпочтения созданы'))

    def create_users(self):
        self.stdout.write('Создание пользователей...')

        # Администратор
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'first_name': 'Админ',
                'last_name': 'Системы',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()

        # Повар
        cook, created = User.objects.get_or_create(
            username='cook',
            defaults={
                'first_name': 'Мария',
                'last_name': 'Поварова',
            }
        )
        if created:
            cook.set_password('cook123')
            cook.save()
            cook.groups.add(Group.objects.get(name='Повара'))

        # Студенты
        students_data = [
            ('student1', 'Иван', 'Иванов', '9А'),
            ('student2', 'Петр', 'Петров', '9Б'),
            ('student3', 'Анна', 'Сидорова', '10А'),
            ('student4', 'Мария', 'Козлова', '10Б'),
            ('student5', 'Дмитрий', 'Смирнов', '11А'),
        ]

        for username, first_name, last_name, grade in students_data:
            student, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                }
            )
            if created:
                student.set_password('student123')
                student.save()

                # Создаём профиль студента
                StudentProfile.objects.get_or_create(
                    user=student,
                    defaults={'grade': grade}
                )

        self.stdout.write(self.style.SUCCESS('✓ Пользователи созданы'))

    def create_dishes(self):
        self.stdout.write('Создание блюд...')

        dishes_data = [
            ('Каша овсяная с молоком', 'Полезный завтрак с витаминами'),
            ('Каша гречневая', 'Традиционное русское блюдо'),
            ('Омлет с сыром', 'Нежный омлет с твёрдым сыром'),
            ('Блинчики с творогом', 'Домашние блинчики'),
            ('Борщ', 'Классический борщ со сметаной'),
            ('Суп куриный с лапшой', 'Лёгкий куриный бульон'),
            ('Котлета с макаронами', 'Сочная котлета с гарниром'),
            ('Рыба запечённая с картофелем', 'Полезное второе блюдо'),
            ('Салат овощной', 'Свежие овощи с маслом'),
            ('Компот из сухофруктов', 'Витаминный напиток'),
        ]

        for name, description in dishes_data:
            Dish.objects.get_or_create(
                name=name,
                defaults={'description': description, 'is_active': True}
            )

        self.stdout.write(self.style.SUCCESS('✓ Блюда созданы'))

    def create_menu(self):
        self.stdout.write('Создание меню...')

        today = timezone.now().date()
        dishes = list(Dish.objects.all())

        # Создаём меню на текущую неделю
        for day_offset in range(0, 7):
            date = today + timedelta(days=day_offset)

            # Завтрак
            menu_breakfast, _ = MenuDay.objects.get_or_create(
                date=date,
                meal_type=MealType.BREAKFAST,
                defaults={'meal_price': Decimal('75.00')}
            )

            for dish in dishes[:4]:  # Первые 4 блюда для завтрака
                MenuItem.objects.get_or_create(
                    menu_day=menu_breakfast,
                    dish=dish,
                    defaults={
                        'planned_portions': 50,
                        'cooked_portions': 48,
                        'issued_portions': 0
                    }
                )

            # Обед
            menu_lunch, _ = MenuDay.objects.get_or_create(
                date=date,
                meal_type=MealType.LUNCH,
                defaults={'meal_price': Decimal('120.00')}
            )

            for dish in dishes[4:]:  # Оставшиеся блюда для обеда
                MenuItem.objects.get_or_create(
                    menu_day=menu_lunch,
                    dish=dish,
                    defaults={
                        'planned_portions': 60,
                        'cooked_portions': 58,
                        'issued_portions': 0
                    }
                )

        self.stdout.write(self.style.SUCCESS('✓ Меню создано'))

    def create_payments(self):
        self.stdout.write('Создание платежей...')

        students = User.objects.filter(student_profile__isnull=False)
        today = timezone.now().date()

        for student in students:
            # Разовая оплата на сегодня
            Payment.objects.get_or_create(
                student=student,
                for_date=today,
                meal_type=MealType.BREAKFAST,
                defaults={
                    'payment_type': PaymentType.ONE_TIME,
                    'status': PaymentStatus.PAID,
                    'amount': Decimal('75.00')
                }
            )

            # Абонемент
            Payment.objects.get_or_create(
                student=student,
                payment_type=PaymentType.SUBSCRIPTION,
                defaults={
                    'status': PaymentStatus.PAID,
                    'amount': Decimal('1000.00')
                }
            )

            Subscription.objects.get_or_create(
                student=student,
                defaults={
                    'meals_left': 10,
                    'is_active': True
                }
            )

        self.stdout.write(self.style.SUCCESS('✓ Платежи созданы'))

    def create_servings(self):
        self.stdout.write('Создание отметок о питании...')

        students = User.objects.filter(student_profile__isnull=False)
        today = timezone.now().date()
        cook = User.objects.filter(groups__name='Повара').first()

        # Создаём отметки на сегодня
        for i, student in enumerate(students[:3]):
            MealServing.objects.get_or_create(
                student=student,
                date=today,
                meal_type=MealType.BREAKFAST,
                defaults={
                    'status': ServingStatus.ISSUED_BY_COOK,
                    'marked_at': timezone.now() - timedelta(hours=2),
                    'issued_at': timezone.now() - timedelta(hours=1),
                    'issued_by': cook
                }
            )

        # Отметившиеся, но не получившие
        for student in students[3:]:
            MealServing.objects.get_or_create(
                student=student,
                date=today,
                meal_type=MealType.BREAKFAST,
                defaults={
                    'status': ServingStatus.MARKED_BY_STUDENT,
                    'marked_at': timezone.now() - timedelta(minutes=30)
                }
            )

        self.stdout.write(self.style.SUCCESS('✓ Отметки созданы'))

    def create_products(self):
        self.stdout.write('Создание продуктов и склада...')

        products_data = [
            ('Мука пшеничная', Unit.KG),
            ('Сахар', Unit.KG),
            ('Соль', Unit.KG),
            ('Масло подсолнечное', Unit.L),
            ('Картофель', Unit.KG),
            ('Морковь', Unit.KG),
            ('Лук репчатый', Unit.KG),
            ('Макароны', Unit.KG),
            ('Гречка', Unit.KG),
            ('Рис', Unit.KG),
        ]

        for name, unit in products_data:
            product, created = Product.objects.get_or_create(
                name=name,
                defaults={'unit': unit}
            )

            if created:
                Stock.objects.create(
                    product=product,
                    qty=Decimal('50.000')
                )

        self.stdout.write(self.style.SUCCESS('✓ Продукты и склад созданы'))
