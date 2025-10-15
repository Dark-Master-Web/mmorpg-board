# 📊 ЧТО БУДЕТ СОЗДАНО
# 🗂️ 10 категорий согласно ТЗ
# 👥 5 пользователей
# 📢 50 объявлений во всех категориях
# 💬 100 откликов с полем is_accepted:
# ✅ ~25 принятых откликов
# ❌ ~75 непросмотренных/непринятых

import os
import django
import random
from datetime import datetime, timedelta

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from board.models import Category, Advert, Response
from django.utils import timezone
from django.db import IntegrityError
from django.utils.text import slugify

User = get_user_model()


def create_test_data():
    print("🎯 Начинаем создание тестовых данных...")

    # 1. Создаем категории согласно ТЗ
    print("🗂️ Создаем категории...")
    categories_names = [
        'Танки', 'Хилы', 'ДД', 'Торговцы', 'Гилдмастеры',
        'Квестгиверы', 'Кузнецы', 'Кожевники', 'Зельевары', 'Мастера заклинаний'
    ]

    categories = []
    for name in categories_names:
        slug = slugify(name)
        try:
            category, created = Category.objects.get_or_create(
                name=name,
                defaults={'slug': slug}
            )
            if created:
                print(f"✅ Создана категория: {category.name}")
            categories.append(category)
        except IntegrityError:
            # Если slug уже существует, пробуем с другим slug
            existing_categories = Category.objects.filter(name=name)
            if existing_categories.exists():
                category = existing_categories.first()
                categories.append(category)
                print(f"⚠️ Категория уже существует: {category.name}")
            else:
                # Пробуем создать с уникальным slug
                slug = f"{slug}-{random.randint(1000, 9999)}"
                category = Category.objects.create(name=name, slug=slug)
                categories.append(category)
                print(f"✅ Создана категория с уникальным slug: {category.name}")

    # 2. Создаем пользователей
    print("👥 Создаем пользователей...")
    users_data = [
        {'username': 'ivan_warrior', 'email': 'ivan@example.com', 'password': 'testpass123'},
        {'username': 'elena_healer', 'email': 'elena@example.com', 'password': 'testpass123'},
        {'username': 'alex_mage', 'email': 'alex@example.com', 'password': 'testpass123'},
        {'username': 'sophia_rogue', 'email': 'sophia@example.com', 'password': 'testpass123'},
        {'username': 'max_blacksmith', 'email': 'max@example.com', 'password': 'testpass123'},
    ]

    users = []
    for user_data in users_data:
        try:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                email=user_data['email'],
                defaults={'is_active': True}
            )
            if created:
                user.set_password(user_data['password'])
                user.save()
                print(f"✅ Создан пользователь: {user.username}")
            users.append(user)
        except IntegrityError:
            print(f"⚠️ Пользователь уже существует: {user_data['username']}")
            user = User.objects.get(username=user_data['username'])
            users.append(user)

    print(f"📂 Категорий доступно: {len(categories)}")

    # 3. Создаем объявления
    print("📢 Создаем объявления...")

    advert_titles = [
        # Танки
        "Ищу танка для рейда на Ониксию", "Опытный танк предлагает услуги", "Нужен МТ для героик",
        "Танк паладин для статик группы", "Учим танковать новых игроков",

        # Хилы
        "Лекарь друид ищет гильдию", "Срочно нужен хил для подземелья", "Шаман рестор для ПвП",
        "Жрец-целитель с опытом 10+ лет", "Исцеляющий монах для рейдов",

        # ДД
        "ДД маг для фарма репутации", "Охотник ищет группу для бг", "Разбойник для прохождения контента",
        "Демон хант с легендаркой", "Энх шаман для топ дамага",

        # Торговцы
        "Продаю редкие реагенты оптом", "Куплю ткани для крафта", "Обмен золота на игровые услуги",
        "Продажа эпик шмоток недорого", "Услуги переносчика через инсты",

        # Гилдмастеры
        "Набор в прогрессивную гильдию", "Ищем активных игроков для ПвЕ", "Гильдия для новичков",
        "Хардкорная ПвП гильдия набирает", "Семейная гильдия ищет членов",

        # Квестгиверы
        "Помощь с прохождением квестов", "Проведу по всем зонам 1-80", "Объясню лор вселенной",
        "Помощь с достижениями квестов", "Гайды по квестам для новичков",

        # Кузнецы
        "Кузнечные услуги любой сложности", "Заточка оружия +50 к урону", "Изготовление брони 400 лвл",
        "Продажа оружия кузнечного дела", "Апгрейд шмоток через крафт",

        # Кожевники
        "Кожевник изготовит сумки", "Продажа кожаной брони", "Чешуйчатые доспехи на заказ",
        "Усиление кожаной брони", "Ремонт предметов кожевника",

        # Зельевары
        "Продажа зелий и эликсиров", "Зелья на все случаи жизни", "Боевые зелья оптом",
        "Зельевар с полным ассортиментом", "Изготовление зелий на заказ",

        # Мастера заклинаний
        "Обучение магии огня", "Заклинания для начинающих", "Рунные слова для оружия",
        "Наложение чар на бижутерию", "Древние заклинания и ритуалы"
    ]

    advert_contents = [
        "Ищу ответственного игрока для совместного прохождения контента. Требования: адекватность, посещаемость, желание прогрессировать.",
        "Предлагаю свои услуги опытного игрока. Имею множество достижений и положительных отзывов.",
        "Наша гильдия ищет новых членов для усиления состава. Предлагаем дружную компанию, регулярные рейды и помощь в прокачке.",
        "Продаю качественные товары собственного производства. Гарантия качества, быстрая доставка, индивидуальный подход.",
        "Помогу освоить игровую механику, объясню тонкости класса и научу эффективно использовать способности.",
        "Ищу группу для регулярных подземелий. Доступен в вечернее время, имею хорошее снаряжение.",
        "Предлагаю обучение для новичков. Помогу разобраться в интерфейсе, освоить базовые механики и выбрать подходящий класс.",
        "Продажа редких материалов и реагентов. Постоянным клиентам скидки, возможен опт.",
        "Набор в статичную группу для прохождения мифик+ подземелий. Требуется стабильный интернет и голосовая связь.",
        "Услуги сопровождения и защиты в ПвП зонах. Гарантирую безопасность и выполнение поставленных задач."
    ]

    adverts = []
    for i in range(50):
        user = random.choice(users)
        category = random.choice(categories)
        days_ago = random.randint(0, 30)
        created_at = timezone.now() - timedelta(days=days_ago)

        try:
            advert = Advert.objects.create(
                author=user,
                category=category,
                title=random.choice(advert_titles),
                content=random.choice(advert_contents),
                created_at=created_at
            )
            adverts.append(advert)
            print(f"📝 Создано объявление #{i + 1}: {advert.title} ({category.name})")
        except IntegrityError as e:
            print(f"⚠️ Ошибка при создании объявления: {e}")
            continue

    # 4. Создаем отклики с проверкой уникальности
    print("💬 Создаем отклики...")

    response_texts = [
        "Здравствуйте! Очень заинтересовался вашим предложением. Готов обсудить детали.",
        "Привет! Есть опыт в данной области, хотел бы присоединиться к вашей группе.",
        "Добрый день! Заинтересован в сотрудничестве. Какие требования к кандидату?",
        "Приветствую! Имею подходящий опыт и снаряжение. Готов приступить сразу.",
        "Здравствуйте! Очень понравилось вашим предложением. Как можно связаться для обсуждения?",
        "Привет! Есть несколько вопросов по вашему объявлению. Можно в личке обсудить?",
        "Добрый вечер! Заинтересован в ваших услугах. Какие условия сотрудничества?",
        "Привет! Выглядит интересно. Есть опыт в подобной деятельности, готов помочь.",
        "Здравствуйте! Хотел бы присоединиться. Какое расписание и требования?",
        "Привет! Отличное предложение! Готов рассмотреть варианты сотрудничества."
    ]

    created_responses = 0
    max_attempts = 200  # Максимальное количество попыток

    for attempt in range(max_attempts):
        if created_responses >= 100:  # Останавливаемся когда создали 100 откликов
            break

        author = random.choice(users)
        advert = random.choice(adverts)

        # Нельзя оставлять отклик на свое объявление
        while author == advert.author:
            author = random.choice(users)

        # Проверяем, не оставлял ли уже этот пользователь отклик на это объявление
        existing_response = Response.objects.filter(author=author, advert=advert).exists()
        if existing_response:
            continue  # Пропускаем если отклик уже существует

        days_ago = random.randint(0, 20)
        created_at = timezone.now() - timedelta(days=days_ago)

        try:
            response = Response.objects.create(
                author=author,
                advert=advert,
                text=random.choice(response_texts),
                created_at=created_at,
                is_accepted=random.choice([True, False, False, False])  # 25% принятых
            )
            created_responses += 1
            print(
                f"💌 Создан отклик #{created_responses} от {author.username} на '{advert.title}' - Принят: {response.is_accepted}")

        except IntegrityError:
            print(f"⚠️ Пропущен дубликат: {author.username} уже откликался на '{advert.title}'")
            continue

    print("\n🎉 Тестовые данные успешно созданы!")
    print(f"🗂️ Категорий: {Category.objects.count()}")
    print(f"👥 Пользователей: {User.objects.count()}")
    print(f"📢 Объявлений: {Advert.objects.count()}")
    print(f"💬 Откликов: {Response.objects.count()}")

    # Статистика по принятым откликам
    accepted_count = Response.objects.filter(is_accepted=True).count()
    print(f"✅ Принятых откликов: {accepted_count}")

    print("\n🔑 Данные для входа:")
    for user in users:
        print(f"Логин: {user.username} | Пароль: testpass123")

    print("\n📊 Статистика по категориям:")
    for category in categories:
        count = Advert.objects.filter(category=category).count()
        print(f"  {category.name}: {count} объявлений")


if __name__ == "__main__":
    create_test_data()