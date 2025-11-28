# profiles/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CustomUser
from .validators import validate_age_limit

class CustomUserCreationForm(UserCreationForm):
    """
    Форма для создания нового пользователя в админке.
    """
    class Meta:
        model = CustomUser
        fields = ('email',)

    # Переопределяем метод save, чтобы он работал корректно с нашим менеджером CustomUserManager
    def save(self, commit=True):
        user = super().save(commit=False)
        # Убедимся, что username не используется
        user.username = user.email
        if commit:
            user.save()
        return user

class CustomUserChangeForm(UserChangeForm):
    """
    Форма для редактирования существующего пользователя в админке.
    """
    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name', 'is_active', 'is_staff', 'is_superuser')

class UserRegistrationForm(forms.ModelForm):
    birth_date = forms.DateField(
        label='Дата рождения',
        widget=forms.DateInput(attrs={'type': 'date'}),
        validators=[validate_age_limit]
    )
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Повторите пароль', widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ('email',)

    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password'] != cd['password2']:
            raise forms.ValidationError('Пароли не совпадают.')
        return cd['password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        user.username = self.cleaned_data['email']
        if commit:
            user.save()
            # Дополнительно: сохраняем дату рождения в профиле сразу при регистрации
            if self.cleaned_data.get('birth_date'):
                user.profile.birth_date = self.cleaned_data['birth_date']
                user.profile.save()
        return user