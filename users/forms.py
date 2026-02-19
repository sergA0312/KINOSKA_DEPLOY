# C:\Users\Lenovo\lesson1\users\forms.py
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from email_validator import validate_email, EmailNotValidError
from .models import Profile

# 1. ФОРМА РЕГИСТРАЦИИ
class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'id': 'id_password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'id': 'id_confirm_password'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        # Проверка уникальности
        if User.objects.filter(email=email).exists():
            raise ValidationError("Эта почта уже занята!")
        # Проверка реальности почты (если библиотека установлена)
        try:
            validate_email(email, check_deliverability=True)
        except (EmailNotValidError, ImportError):
            # Если библиотеки нет, просто пропустим проверку на существование
            pass
        return email

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('password') != cleaned_data.get('confirm_password'):
            raise ValidationError("Пароли не совпадают!")
        return cleaned_data

# 2. ФОРМА ВХОДА (ИМЕННО ЕЁ НЕ ХВАТАЛО)
class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Введите логин'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Введите пароль'}))

# 3. ФОРМА РЕДАКТИРОВАНИЯ ПРОФИЛЯ
class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'bio']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control bg-dark text-white', 'rows': 3}),
        }