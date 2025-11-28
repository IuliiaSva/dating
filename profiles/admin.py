from django.contrib import admin
from .models import CustomUser, Profile, Photo, LikeDislike

class PhotoInline(admin.TabularInline):
    model = Photo
    extra = 1
    readonly_fields = ('uploaded_at',)

class ProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user_email', 'city', 'gender', 'age')
    list_filter = ('gender', 'status', 'city')
    search_fields = ('full_name', 'city', 'user__email')
    inlines = [PhotoInline]

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email пользователя'

fieldsets = (
        (None, {'fields': ('user', 'full_name', 'birth_date', 'gender', 'city', 'hobbies', 'status')}),
        ('Фотографии', {'fields': ('main_photo',)}),
        ('Приватность', {'fields': ('privacy_show_age', 'privacy_show_status')}),
    )

admin.site.register(CustomUser)
admin.site.register(Profile)
admin.site.register(Photo)
admin.site.register(LikeDislike)