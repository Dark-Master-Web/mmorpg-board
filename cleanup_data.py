#Использовать для очистки базы данных после тестирования!!!

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from board.models import Advert, Response

User = get_user_model()


def safe_cleanup():
    # Удаляем только данные тестовых пользователей
    test_usernames = ['ivan_warrior', 'elena_healer', 'alex_mage', 'sophia_rogue', 'max_blacksmith']

    test_users = User.objects.filter(username__in=test_usernames)

    # Удаляем отклики тестовых пользователей
    Response.objects.filter(author__in=test_users).delete()
    print("✅ Отклики тестовых пользователей удалены")

    # Удаляем объявления тестовых пользователей
    Advert.objects.filter(author__in=test_users).delete()
    print("✅ Объявления тестовых пользователей удалены")

    # Удаляем самих тестовых пользователей
    deleted_count = test_users.delete()
    print(f"✅ Тестовые пользователи удалены: {deleted_count}")

    print("🎉 Безопасная очистка завершена!")


if __name__ == "__main__":
    safe_cleanup()