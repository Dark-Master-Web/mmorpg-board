from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from accounts.models import CustomUser


def send_response_notification(response):
    """Отправка уведомления о новом отклике автору объявления"""
    subject = f'Новый отклик на ваше объявление: {response.advert.title}'

    # HTML версия письма
    html_message = render_to_string('emails/response_notification.html', {
        'response': response,
        'advert': response.advert,
    })

    # Текстовая версия
    plain_message = strip_tags(html_message)

    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[response.advert.author.email],
        html_message=html_message,
        fail_silently=False,
    )


def send_response_accepted_notification(response):
    """Отправка уведомления о принятии отклика автору отклика"""
    subject = f'Ваш отклик принят! - {response.advert.title}'

    html_message = render_to_string('emails/response_accepted.html', {
        'response': response,
        'advert': response.advert,
    })

    plain_message = strip_tags(html_message)

    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[response.author.email],
        html_message=html_message,
        fail_silently=False,
    )


def send_newsletter(newsletter):
    """Отправка рассылки всем активным пользователям"""
    active_users = CustomUser.objects.filter(is_active=True, email_confirmed=True)
    recipient_emails = [user.email for user in active_users]

    subject = newsletter.title

    html_message = render_to_string('emails/newsletter.html', {
        'newsletter': newsletter,
    })

    plain_message = strip_tags(html_message)

    # Отправка массовой рассылки
    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=recipient_emails,
        html_message=html_message,
        fail_silently=False,
    )

    # Помечаем рассылку как отправленную
    newsletter.is_sent = True
    newsletter.save()


def send_registration_confirmation(email, code):
    """Отправка кода подтверждения регистрации"""
    subject = 'Подтверждение регистрации - MMORPG Board'

    # Создаем HTML версию письма с вашим красивым шаблоном
    html_message = render_to_string('emails/registration_confirmation.html', {
        'code': code,
        'email': email,
    })

    # Создаем текстовую версию (для почтовых клиентов без HTML)
    plain_message = f"""
Добро пожаловать на MMORPG Board!

Для завершения регистрации используйте следующий код подтверждения:

{code}

Инструкции:
1. Вернитесь на сайт MMORPG Board
2. Перейдите на страницу подтверждения email
3. Введите указанный выше 6-значный код
4. Нажмите "Подтвердить" для активации аккаунта

Ссылка для подтверждения: http://localhost:8000/accounts/email-confirm/

Важно: Этот код действителен в течение 24 часов.

Если вы не запрашивали регистрацию, проигнорируйте это письмо.

С уважением,
Команда MMORPG Board
"""

    try:
        result = send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            html_message=html_message,
            fail_silently=False,
        )
        print(f"Email отправлен на {email}. Результат: {result}")
        return True
    except Exception as e:
        print(f"Ошибка отправки email на {email}: {e}")
        return False