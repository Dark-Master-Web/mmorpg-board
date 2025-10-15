from django import forms
from ckeditor.widgets import CKEditorWidget
from .models import Advert, Response, Newsletter

class AdvertForm(forms.ModelForm):
    class Meta:
        model = Advert
        fields = ['title', 'category', 'content']
        widgets = {
            'content': CKEditorWidget(),
        }

class ResponseForm(forms.ModelForm):
    class Meta:
        model = Response
        fields = ['text']  # ИСПРАВЛЕНО: используем поле 'text' вместо 'content'
        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Напишите ваш отклик здесь...'
            }),
        }

class NewsletterForm(forms.ModelForm):
    class Meta:
        model = Newsletter
        fields = ['title', 'content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'Содержание рассылки...'
            }),
        }