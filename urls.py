from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic.base import TemplateView
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Админка
    path('admin/', admin.site.urls),

    # Главная страница
    path('', TemplateView.as_view(template_name='home.html'), name='home'),

    # Приложение board
    path('board/', include('board.urls')),

    # Аутентификация - ВАЖНО: используем правильные имена
    path('accounts/login/', auth_views.LoginView.as_view(
        template_name='registration/login.html'
    ), name='login'),

    path('accounts/logout/', auth_views.LogoutView.as_view(
        next_page='/'
    ), name='logout'),

    # Временный URL для регистрации
    path('accounts/register/', TemplateView.as_view(
        template_name='registration/register.html'
    ), name='register'),

    # CKEditor
    path('ckeditor/', include('ckeditor_uploader.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Обработчики ошибок
handler403 = 'board.views.handler403'
handler404 = 'board.views.handler404'
handler500 = 'board.views.handler500'