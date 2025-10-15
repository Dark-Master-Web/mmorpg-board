from django.contrib import admin
from .models import Category, Advert, Response, Newsletter


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    list_display_links = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('name',)


@admin.register(Advert)
class AdvertAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'created_at', 'is_published')
    list_display_links = ('title',)
    list_filter = ('category', 'created_at', 'is_published')
    list_editable = ('is_published',)
    search_fields = ('title', 'content', 'author__username')
    raw_id_fields = ('author',)
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'category', 'content')
        }),
        ('Дополнительно', {
            'fields': ('author', 'is_published'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ('advert', 'author', 'created_at', 'is_accepted', 'preview_text')
    list_display_links = ('advert',)
    list_filter = ('is_accepted', 'created_at', 'advert__category')
    list_editable = ('is_accepted',)
    search_fields = ('text', 'advert__title', 'author__username')
    raw_id_fields = ('advert', 'author')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

    def preview_text(self, obj):
        """Превью текста отклика"""
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text

    preview_text.short_description = 'Текст отклика'


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at', 'is_sent')  # ИСПРАВЛЕНО: sent_at -> created_at
    list_display_links = ('title',)
    list_filter = ('is_sent', 'created_at')
    list_editable = ('is_sent',)
    search_fields = ('title', 'content', 'author__username')
    raw_id_fields = ('author',)
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

    fieldsets = (
        ('Содержание рассылки', {
            'fields': ('title', 'content')
        }),
        ('Статус', {
            'fields': ('author', 'is_sent'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        """Автоматически устанавливаем автора при создании"""
        if not obj.pk:
            obj.author = request.user
        super().save_model(request, obj, form, change)