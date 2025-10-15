from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden, HttpResponseNotFound, HttpResponseServerError
from .models import Advert, Response, Category, Newsletter
from .forms import AdvertForm, ResponseForm, NewsletterForm
from .utils import send_response_notification, send_response_accepted_notification, send_newsletter


class AdvertListView(ListView):
    model = Advert
    template_name = 'board/advert_list.html'
    context_object_name = 'adverts'
    paginate_by = 10

    def get_queryset(self):
        queryset = Advert.objects.filter(is_published=True).order_by('-created_at')
        category_id = self.request.GET.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # Поиск по заголовку и содержанию
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) |
                Q(content__icontains=search_query)
            )

        # Фильтрация по автору
        author_id = self.request.GET.get('author')
        if author_id:
            queryset = queryset.filter(author_id=author_id)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['selected_category'] = self.request.GET.get('category')
        return context


class AdvertDetailView(DetailView):
    model = Advert
    template_name = 'board/advert_detail.html'
    context_object_name = 'advert'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['responses'] = self.object.responses.all().order_by('-created_at')
        context['response_form'] = ResponseForm()

        # Проверяем, оставлял ли текущий пользователь отклик
        if self.request.user.is_authenticated:
            context['user_has_response'] = Response.objects.filter(
                advert=self.object,
                author=self.request.user
            ).exists()
        else:
            context['user_has_response'] = False

        return context


class AdvertCreateView(LoginRequiredMixin, CreateView):
    model = Advert
    form_class = AdvertForm
    template_name = 'board/advert_form.html'
    success_url = reverse_lazy('board:advert_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Объявление успешно создано!')
        return super().form_valid(form)


class AdvertUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Advert
    form_class = AdvertForm
    template_name = 'board/advert_form.html'
    success_url = reverse_lazy('board:advert_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context

    def test_func(self):
        advert = self.get_object()
        return self.request.user == advert.author

    def form_valid(self, form):
        messages.success(self.request, 'Объявление успешно обновлено!')
        return super().form_valid(form)


class AdvertDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Advert
    template_name = 'board/advert_confirm_delete.html'
    success_url = reverse_lazy('board:advert_list')

    def test_func(self):
        advert = self.get_object()
        return self.request.user == advert.author

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Объявление успешно удалено!')
        return super().delete(request, *args, **kwargs)


class ResponseCreateView(LoginRequiredMixin, CreateView):
    model = Response
    form_class = ResponseForm

    def form_valid(self, form):
        advert = get_object_or_404(Advert, id=self.kwargs['advert_id'])
        form.instance.author = self.request.user
        form.instance.advert = advert

        # Проверяем, не оставлял ли пользователь уже отклик на это объявление
        if Response.objects.filter(author=self.request.user, advert=advert).exists():
            messages.error(self.request, 'Вы уже оставляли отклик на это объявление!')
            return redirect('board:advert_detail', pk=advert.id)

        response = form.save()
        messages.success(self.request, 'Отклик успешно отправлен!')

        # Отправляем уведомление автору объявления
        send_response_notification(response)

        return redirect('board:advert_detail', pk=advert.id)

    def form_invalid(self, form):
        advert = get_object_or_404(Advert, id=self.kwargs['advert_id'])
        messages.error(self.request, 'Ошибка при отправке отклика!')
        return redirect('board:advert_detail', pk=advert.id)


class ResponseManageView(LoginRequiredMixin, ListView):
    template_name = 'board/response_manage.html'
    context_object_name = 'incoming_responses'
    paginate_by = 10

    def get_queryset(self):
        # Входящие отклики (на объявления пользователя) с фильтрацией
        queryset = Response.objects.filter(
            advert__author=self.request.user
        ).select_related('advert', 'author').order_by('-created_at')

        # Фильтрация по объявлению
        advert_filter = self.request.GET.get('advert')
        if advert_filter:
            queryset = queryset.filter(advert_id=advert_filter)

        # Фильтрация по статусу
        status_filter = self.request.GET.get('status')
        if status_filter == 'accepted':
            queryset = queryset.filter(is_accepted=True)
        elif status_filter == 'pending':
            queryset = queryset.filter(is_accepted=False)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Исходящие отклики (отправленные пользователем)
        context['outgoing_responses'] = Response.objects.filter(
            author=self.request.user
        ).exclude(advert__author=self.request.user).select_related('advert').order_by('-created_at')

        # Список объявлений пользователя для фильтра
        context['user_adverts'] = Advert.objects.filter(author=self.request.user)

        # Счетчики для бейджей
        context['unread_responses_count'] = Response.objects.filter(
            advert__author=self.request.user,
            is_accepted=False
        ).count()

        # Параметры фильтров для сохранения состояния
        context['current_advert_filter'] = self.request.GET.get('advert', '')
        context['current_status_filter'] = self.request.GET.get('status', '')

        return context


def response_accept(request, pk):
    response = get_object_or_404(Response, id=pk)

    if request.user != response.advert.author:
        return HttpResponseForbidden()

    response.is_accepted = True
    response.save()

    # Отправляем уведомление автору отклика о принятии
    send_response_accepted_notification(response)

    messages.success(request, 'Отклик принят! Автор уведомлен по email.')
    return redirect('board:response_manage')


class ResponseDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Response
    template_name = 'board/response_confirm_delete.html'
    success_url = reverse_lazy('board:response_manage')

    def test_func(self):
        response = self.get_object()
        return (self.request.user == response.author or
                self.request.user == response.advert.author)

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Отклик удален!')
        return super().delete(request, *args, **kwargs)


class NewsletterListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Newsletter
    template_name = 'board/newsletter_list.html'
    context_object_name = 'newsletters'
    paginate_by = 10

    def test_func(self):
        return self.request.user.is_staff

    def get_queryset(self):
        return Newsletter.objects.all().order_by('-created_at')


class NewsletterCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Newsletter
    form_class = NewsletterForm
    template_name = 'board/newsletter_form.html'
    success_url = reverse_lazy('board:newsletter_list')

    def test_func(self):
        return self.request.user.is_staff

    def form_valid(self, form):
        newsletter = form.save(commit=False)
        newsletter.author = self.request.user

        if 'send' in self.request.POST:
            # Отправляем рассылку сразу
            newsletter.is_sent = True
            newsletter.save()
            send_newsletter(newsletter)
            messages.success(self.request, 'Рассылка отправлена всем пользователям!')
        else:
            # Сохраняем как черновик
            newsletter.is_sent = False
            newsletter.save()
            messages.success(self.request, 'Рассылка сохранена как черновик!')

        return super().form_valid(form)


# Обработчики ошибок
def handler403(request, exception):
    return render(request, '403.html', status=403)


def handler404(request, exception):
    return render(request, '404.html', status=404)


def handler500(request):
    return render(request, '500.html', status=500)