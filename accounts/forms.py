from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите ваш email'
        })
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Явное определение placeholder'ов для каждого поля
        placeholders = {
            'username': 'Придумайте имя пользователя',
            'password1': 'Введите пароль',
            'password2': 'Повторите пароль',
        }

        # Безопасная установка placeholder'ов
        for field_name, placeholder in placeholders.items():
            if field_name in self.fields:
                self.fields[field_name].widget.attrs.update({
                    'class': 'form-control',
                    'placeholder': placeholder
                })

        # Убираем помощь по паролю (опционально)
        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class EmailConfirmationForm(forms.Form):
    confirmation_code = forms.CharField(
        max_length=6,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите код из email',
            'maxlength': '6'
        }),
        label='Код подтверждения'
    )

    def clean_confirmation_code(self):
        code = self.cleaned_data['confirmation_code'].strip().upper()
        if len(code) != 6:
            raise forms.ValidationError('Код должен содержать 6 символов')
        return code