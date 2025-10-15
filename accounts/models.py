from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True, verbose_name="Email")
    email_confirmed = models.BooleanField(default=False, verbose_name="Email подтвержден")
    email_confirmation_code = models.CharField(
        max_length=6,
        blank=True,
        verbose_name="Код подтверждения email"
    )

    # Дополнительные поля
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name="Аватар"
    )
    bio = models.TextField(
        max_length=500,
        blank=True,
        verbose_name="О себе"
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ['-date_joined']

    def __str__(self):
        return self.username

    def clean(self):
        """Валидация email"""
        if self.email:
            self.email = self.email.lower()

        # Проверка уникальности email
        if CustomUser.objects.filter(email=self.email).exclude(pk=self.pk).exists():
            raise ValidationError({'email': 'Пользователь с таким email уже существует'})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)