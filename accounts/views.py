from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, FormView
from django.contrib import messages
from django.contrib.auth import login
from django.core.mail import send_mail
from django.conf import settings
import random
import string
from .models import CustomUser
from .forms import CustomUserCreationForm, EmailConfirmationForm
from board.utils import send_registration_confirmation


class RegisterView(CreateView):
    model = CustomUser
    form_class = CustomUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('accounts:email_confirmation_sent')

    def form_valid(self, form):
        # Генерируем код подтверждения (только заглавные буквы и цифры)
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

        user = form.save(commit=False)
        user.email_confirmation_code = code
        user.is_active = False  # Деактивируем до подтверждения email
        user.save()

        # Отправляем email с кодом подтверждения
        email_sent = send_registration_confirmation(user.email, code)

        if email_sent:
            messages.info(self.request,
                          f'Код подтверждения отправлен на email: {user.email}. '
                          f'Проверьте вашу почту (в консоли сервера в режиме разработки).')
        else:
            messages.error(self.request,
                           'Ошибка отправки email. Пожалуйста, попробуйте еще раз или обратитесь к администратору.')
            return self.form_invalid(form)

        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Пожалуйста, исправьте ошибки в форме.')
        return super().form_invalid(form)


class EmailConfirmView(FormView):
    template_name = 'accounts/email_confirm.html'
    form_class = EmailConfirmationForm
    success_url = reverse_lazy('board:advert_list')

    def form_valid(self, form):
        code = form.cleaned_data['confirmation_code'].strip().upper()

        try:
            user = CustomUser.objects.get(
                email_confirmation_code=code,
                is_active=False
            )
            # Активируем пользователя
            user.is_active = True
            user.email_confirmed = True
            user.email_confirmation_code = ''  # Очищаем код после подтверждения
            user.save()

            # Автоматически логиним пользователя после подтверждения
            login(self.request, user)

            messages.success(self.request,
                             f'Email успешно подтвержден! Добро пожаловать, {user.username}!')
            return super().form_valid(form)

        except CustomUser.DoesNotExist:
            form.add_error('confirmation_code',
                           'Неверный код подтверждения. Возможно email уже активирован или код устарел.')
            messages.error(self.request,
                           'Неверный код подтверждения. Пожалуйста, проверьте код и попробуйте еще раз.')
            return self.form_invalid(form)


class EmailConfirmationSentView(TemplateView):
    template_name = 'accounts/email_confirmation_sent.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['email_confirm_url'] = reverse_lazy('accounts:email_confirm')
        return context


from django.contrib.auth.views import LoginView, LogoutView


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'

    def form_valid(self, form):
        user = form.get_user()
        messages.success(self.request, f'Добро пожаловать, {user.username}!')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request,
                       'Ошибка входа. Проверьте имя пользователя и пароль.')
        return super().form_invalid(form)


class CustomLogoutView(LogoutView):
    next_page = 'board:advert_list'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, 'Вы успешно вышли из системы.')
        return super().dispatch(request, *args, **kwargs)