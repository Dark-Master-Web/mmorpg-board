from django.urls import path
from . import views

app_name = 'board'

urlpatterns = [
    # Объявления
    path('', views.AdvertListView.as_view(), name='advert_list'),  # ИСПРАВЛЕНО: убрал board: из name
    path('advert/<int:pk>/', views.AdvertDetailView.as_view(), name='advert_detail'),
    path('advert/create/', views.AdvertCreateView.as_view(), name='advert_create'),
    path('advert/<int:pk>/edit/', views.AdvertUpdateView.as_view(), name='advert_update'),
    path('advert/<int:pk>/delete/', views.AdvertDeleteView.as_view(), name='advert_delete'),

    # Отклики
    path('response/create/<int:advert_id>/', views.ResponseCreateView.as_view(), name='response_create'),
    path('responses/', views.ResponseManageView.as_view(), name='response_manage'),
    path('response/<int:pk>/accept/', views.response_accept, name='response_accept'),
    path('response/<int:pk>/delete/', views.ResponseDeleteView.as_view(), name='response_delete'),

    # Рассылки (только для staff)
    path('newsletters/', views.NewsletterListView.as_view(), name='newsletter_list'),
    path('newsletter/create/', views.NewsletterCreateView.as_view(), name='newsletter_create'),
]