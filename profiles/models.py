# profiles/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
import datetime
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
import os
from .validators import validate_age_limit


class CustomUser(AbstractUser):

    email = models.EmailField(unique=True, null=False, blank=False)

    USERNAME_FIELD = 'email'

    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email

class Profile(models.Model):
    GENDER_CHOICES = (
        ('M', 'Мужской'),
        ('F', 'Женский'),
    )

    STATUS_CHOICES = (
        ('IN_SEARCH', 'В поиске'),
        ('BUSY', 'Занят'),
        ('COMPLICATED', 'Все сложно'),
    )

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')

    full_name = models.CharField(max_length=255, blank=True, verbose_name="ФИО")
    city = models.CharField(max_length=100, blank=True, verbose_name="Город")
    hobbies = models.TextField(blank=True, verbose_name="Увлечения")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='IN_SEARCH', verbose_name="Статус")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, verbose_name="Пол")
    birth_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Дата рождения",
        validators=[validate_age_limit]  # <-- Применяем валидатор здесь
    )

    main_photo = models.OneToOneField('Photo', on_delete=models.SET_NULL, null=True, blank=True,
                                      related_name='is_main_photo_for_profile')


    privacy_show_age = models.BooleanField(default=True, verbose_name="Показывать возраст")
    privacy_show_status = models.BooleanField(default=True, verbose_name="Показывать статус")

    def __str__(self):
        return f'Профиль пользователя {self.user.email}'

    @property
    def age(self):
        if self.birth_date:
            today = datetime.date.today()
            return today.year - self.birth_date.year - (
                        (today.month, today.day) < (self.birth_date.month, self.birth_date.day))
        return None

class Photo(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='profile_photos/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']



class LikeDislike(models.Model):
    user_from = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='likes_sent')
    user_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='likes_received')
    is_like = models.BooleanField(default=True)
    timestamp = models.DateTimeField(auto_now_add=True)


class Match(models.Model):

    user1 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='matches_as_user1')
    user2 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='matches_as_user2')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        unique_together = ('user1', 'user2')
        verbose_name = "Матч"
        verbose_name_plural = "Матчи"

    def __str__(self):
        return f'Матч между {self.user1.email} и {self.user2.email}'


class Invitation(models.Model):
    STATUS_CHOICES = (
        ('SENT', 'Отправлено'),
        ('ACCEPTED', 'Принято'),
        ('DECLINED', 'Отклонено'),
    )
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name='invitations')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_invitations')
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 related_name='received_invitations')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='SENT')
    message = models.TextField(blank=True, verbose_name="Сообщение к приглашению")
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Приглашение от {self.sender.email} к {self.receiver.email} ({self.status})'
@receiver(post_delete, sender=Photo)
def delete_photo_file_on_delete(sender, instance, **kwargs):
    if instance.image:
        file_path = instance.image.path
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"Файл удален: {file_path}")


@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    if created:

        Profile.objects.create(user=instance)


@receiver(post_save, sender=CustomUser)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()
