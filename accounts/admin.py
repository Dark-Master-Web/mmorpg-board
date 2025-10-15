from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'email_confirmed', 'is_staff')
    list_filter = ('email_confirmed', 'is_staff', 'is_superuser')