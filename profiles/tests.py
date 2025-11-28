# profiles/tests.py
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from datetime import date, timedelta
from .models import Profile, LikeDislike, Match

CustomUser = get_user_model()


class InteractionSystemTests(TestCase):
    def setUp(self):
        # 1. Создаем двух тестовых пользователей с профилями
        self.user_a = CustomUser.objects.create_user(
            email='user_a@example.com',
            username='user_a',
            password='password123'
        )
        self.user_b = CustomUser.objects.create_user(
            email='user_b@example.com',
            username='user_b',
            password='password123'
        )

        # Убедимся, что профили созданы сигналами
        self.profile_a = self.user_a.profile
        self.profile_b = self.user_b.profile

        # Заполняем минимальные данные профиля, включая дату рождения (для возраста > 18)
        self.profile_a.birth_date = date.today() - timedelta(days=20 * 365)
        self.profile_a.gender = 'M'
        self.profile_a.save()

        self.profile_b.birth_date = date.today() - timedelta(days=21 * 365)
        self.profile_b.gender = 'F'
        self.profile_b.save()

        # 2. Создаем клиент (имитирует браузер) и логиним user_a
        self.client = Client()
        self.client.login(email='user_a@example.com', password='password123')

        # URL для взаимодействия (random_profile_view обрабатывает POST)
        self.interact_url = reverse('random_profile')

    def test_like_action(self):
        """
        Проверяет, что single Like сохраняется в базе данных.
        """
        # Отправляем POST-запрос: user_a лайкает user_b
        response = self.client.post(self.interact_url, {
            'user_to_id': self.user_b.id,
            'action': 'like'
        }, follow=True)  # follow=True отслеживает редиректы

        # Проверяем, что создалась запись LikeDislike
        self.assertEqual(LikeDislike.objects.count(), 1)
        like = LikeDislike.objects.first()
        self.assertEqual(like.user_from, self.user_a)
        self.assertEqual(like.user_to, self.user_b)
        self.assertTrue(like.is_like)

        # Проверяем, что Match еще не создан
        self.assertEqual(Match.objects.count(), 0)

    def test_dislike_action(self):
        """
        Проверяет, что Dislike сохраняется в базе данных.
        """
        # Отправляем POST-запрос: user_a дизлайкает user_b
        response = self.client.post(self.interact_url, {
            'user_to_id': self.user_b.id,
            'action': 'dislike'
        }, follow=True)

        # Проверяем, что создалась запись LikeDislike и is_like=False
        self.assertEqual(LikeDislike.objects.count(), 1)
        dislike = LikeDislike.objects.first()
        self.assertFalse(dislike.is_like)

    def test_match_creation(self):
        """
        Проверяет, что Match создается при взаимном лайке.
        """
        # Сначала user_b лайкает user_a (делаем это напрямую через модель)
        LikeDislike.objects.create(
            user_from=self.user_b,
            user_to=self.user_a,
            is_like=True
        )

        self.assertEqual(Match.objects.count(), 0)  # Пока матча нет

        # user_a лайкает user_b (через POST-запрос, который содержит логику мэтча)
        response = self.client.post(self.interact_url, {
            'user_to_id': self.user_b.id,
            'action': 'like'
        }, follow=True)

        # Проверяем, что Match был создан
        self.assertEqual(Match.objects.count(), 1)
        match = Match.objects.first()
        # Проверяем, что пользователи в матче отсортированы по ID (для unique_together)
        self.assertEqual(match.user1.id, min(self.user_a.id, self.user_b.id))
        self.assertEqual(match.user2.id, max(self.user_a.id, self.user_b.id))

        # Проверяем, что Django messages сработал
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), f'🎉 У вас мэтч с {self.user_b.email}!')

    def test_profile_exclusion_after_interaction(self):
        """
        Проверяет, что просмотренный профиль исключается из следующей выдачи случайных профилей.
        """
        # Отправляем POST-запрос: user_a лайкает user_b
        self.client.post(self.interact_url, {
            'user_to_id': self.user_b.id,
            'action': 'like'
        }, follow=True)

        # Отправляем GET-запрос на random_profile (имитируем следующую загрузку страницы)
        response = self.client.get(self.interact_url)

        # В контексте страницы не должно быть user_b.profile
        self.assertNotEqual(response.context['profile'], self.profile_b)

        # Если в базе нет других пользователей, context['profile'] будет None
        # Проверим, что profile_b был в списке исключенных ID
        excluded_ids = list(LikeDislike.objects.filter(user_from=self.user_a).values_list('user_to_id', flat=True))
        self.assertIn(self.user_b.id, excluded_ids)
