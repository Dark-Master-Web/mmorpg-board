from django.db import models
from django.urls import reverse
from django.core.exceptions import ValidationError
from ckeditor.fields import RichTextField
from accounts.models import CustomUser


class Category(models.Model):
    """Модель категорий для объявлений"""
    name = models.CharField(max_length=50, unique=True, verbose_name="Название категории")
    slug = models.SlugField(unique=True, verbose_name="URL-идентификатор")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """Автоматическое создание slug при сохранении"""
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Advert(models.Model):
    """Модель объявлений/постов"""
    title = models.CharField(
        max_length=255,
        verbose_name="Заголовок объявления"
    )
    content = RichTextField(verbose_name="Содержание объявления")
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        verbose_name="Категория"
    )
    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        verbose_name="Автор"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления"
    )
    is_published = models.BooleanField(
        default=True,
        verbose_name="Опубликовано"
    )

    class Meta:
        verbose_name = "Объявление"
        verbose_name_plural = "Объявления"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['category']),
            models.Index(fields=['author']),
            models.Index(fields=['is_published']),
        ]

    def __str__(self):
        return f"{self.title} (автор: {self.author.username})"

    def get_absolute_url(self):
        return reverse('board:advert_detail', kwargs={'pk': self.pk})

    def clean(self):
        """Валидация данных перед сохранением"""
        if len(self.title.strip()) < 5:
            raise ValidationError({
                'title': 'Заголовок должен содержать минимум 5 символов'
            })

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Response(models.Model):
    """Модель откликов на объявления"""
    advert = models.ForeignKey(
        Advert,
        on_delete=models.CASCADE,
        related_name='responses',
        verbose_name="Объявление"
    )
    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        verbose_name="Автор отклика"
    )
    text = models.TextField(
        max_length=1000,
        verbose_name="Текст отклика"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )
    is_accepted = models.BooleanField(
        default=False,
        verbose_name="Принят"
    )

    class Meta:
        verbose_name = "Отклик"
        verbose_name_plural = "Отклики"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['advert']),
            models.Index(fields=['author']),
            models.Index(fields=['is_accepted']),
        ]
        # Один пользователь может оставить только один отклик на объявление
        constraints = [
            models.UniqueConstraint(
                fields=['advert', 'author'],
                name='unique_response_per_advert'
            )
        ]

    def __str__(self):
        status = "Принят" if self.is_accepted else "Ожидает"
        return f"Отклик на '{self.advert.title}' от {self.author.username} ({status})"

    def get_absolute_url(self):
        return reverse('board:advert_detail', kwargs={'pk': self.advert.pk})

    def clean(self):
        """Валидация отклика"""
        if len(self.text.strip()) < 10:
            raise ValidationError({
                'text': 'Текст отклика должен содержать минимум 10 символов'
            })

        # Нельзя оставлять отклик на свое объявление
        if self.author == self.advert.author:
            raise ValidationError(
                "Вы не можете оставить отклик на свое собственное объявление"
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


class Newsletter(models.Model):
    """Модель рассылки для пользователей"""
    title = models.CharField(
        max_length=255,
        verbose_name="Заголовок рассылки"
    )
    content = models.TextField(
        verbose_name="Содержание рассылки"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )
    author = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        verbose_name="Автор рассылки"
    )
    is_sent = models.BooleanField(
        default=False,
        verbose_name="Отправлено"
    )

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        ordering = ['-created_at']

    def __str__(self):
        status = "Отправлено" if self.is_sent else "Черновик"
        return f"{self.title} ({status})"

    def get_absolute_url(self):
        return reverse('board:newsletter_list')


def create_default_categories():
    """Создание предустановленных категорий MMORPG"""
    categories = [
        'Танки', 'Хилы', 'ДД', 'Торговцы', 'Гилдмастеры',
        'Квестгиверы', 'Кузнецы', 'Кожевники', 'Зельевары', 'Мастера заклинаний'
    ]

    for category_name in categories:
        Category.objects.get_or_create(
            name=category_name,
            defaults={'slug': category_name.lower()}
        )