# profiles/admin.py
from django.contrib import admin
from .models import CustomUser, Profile, Photo, LikeDislike

# Просто регистрируем модели, используя стандартный Admin interface.
# Здесь будет много полей, но не будет ошибок валидации при создании пользователя.

class PhotoInline(admin.TabularInline): # Или admin.StackedInline для другого вида отображения
    model = Photo
    extra = 1 # Количество пустых форм для добавления новых фото
    readonly_fields = ('uploaded_at',) # Делаем дату загрузки только для чтения

# 2. Создаем класс Admin для профиля и добавляем в него Inline
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user_email', 'city', 'gender', 'age')
    list_filter = ('gender', 'status', 'city')
    search_fields = ('full_name', 'city', 'user__email')
    inlines = [PhotoInline] # Добавляем галерею внутрь формы профиля

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email пользователя'

fieldsets = (
        (None, {'fields': ('user', 'full_name', 'birth_date', 'gender', 'city', 'hobbies', 'status')}),
        ('Фотографии', {'fields': ('main_photo',)}), # Поле выбора главного фото
        ('Приватность', {'fields': ('privacy_show_age', 'privacy_show_status')}),
    )

admin.site.register(CustomUser)
admin.site.register(Profile)
admin.site.register(Photo)
admin.site.register(LikeDislike)