# profiles/tests.py
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from datetime import date, timedelta
from .models import Profile, LikeDislike, Match

CustomUser = get_user_model()


class InteractionSystemTests(TestCase):
    def setUp(self):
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

        self.profile_a = self.user_a.profile
        self.profile_b = self.user_b.profile

        self.profile_a.birth_date = date.today() - timedelta(days=20 * 365)
        self.profile_a.gender = 'M'
        self.profile_a.save()

        self.profile_b.birth_date = date.today() - timedelta(days=21 * 365)
        self.profile_b.gender = 'F'
        self.profile_b.save()

        self.client = Client()
        self.client.login(email='user_a@example.com', password='password123')

        self.interact_url = reverse('random_profile')

    def test_like_action(self):

        response = self.client.post(self.interact_url, {
            'user_to_id': self.user_b.id,
            'action': 'like'
        }, follow=True)

        self.assertEqual(LikeDislike.objects.count(), 1)
        like = LikeDislike.objects.first()
        self.assertEqual(like.user_from, self.user_a)
        self.assertEqual(like.user_to, self.user_b)
        self.assertTrue(like.is_like)

        self.assertEqual(Match.objects.count(), 0)

    def test_dislike_action(self):

        response = self.client.post(self.interact_url, {
            'user_to_id': self.user_b.id,
            'action': 'dislike'
        }, follow=True)

        self.assertEqual(LikeDislike.objects.count(), 1)
        dislike = LikeDislike.objects.first()
        self.assertFalse(dislike.is_like)

    def test_match_creation(self):

        LikeDislike.objects.create(
            user_from=self.user_b,
            user_to=self.user_a,
            is_like=True
        )

        self.assertEqual(Match.objects.count(), 0)


        response = self.client.post(self.interact_url, {
            'user_to_id': self.user_b.id,
            'action': 'like'
        }, follow=True)


        self.assertEqual(Match.objects.count(), 1)
        match = Match.objects.first()
        self.assertEqual(match.user1.id, min(self.user_a.id, self.user_b.id))
        self.assertEqual(match.user2.id, max(self.user_a.id, self.user_b.id))

        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), f'🎉 У вас мэтч с {self.user_b.email}!')

    def test_profile_exclusion_after_interaction(self):

        self.client.post(self.interact_url, {
            'user_to_id': self.user_b.id,
            'action': 'like'
        }, follow=True)

        response = self.client.get(self.interact_url)

        self.assertNotEqual(response.context['profile'], self.profile_b)

        excluded_ids = list(LikeDislike.objects.filter(user_from=self.user_a).values_list('user_to_id', flat=True))
        self.assertIn(self.user_b.id, excluded_ids)
