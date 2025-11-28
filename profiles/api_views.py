# profiles/api_views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import LikeDislike, CustomUser, Match
from .serializers import LikeDislikeSerializer
from django.db.models import Q


class InteractAPI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user_to_id = request.data.get('user_to_id')
        action = request.data.get('action')  # 'like' or 'dislike'
        user_from = request.user

        if not user_to_id or action not in ['like', 'dislike']:
            return Response({"error": "Неверные данные"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user_to = CustomUser.objects.get(id=user_to_id)
        except CustomUser.DoesNotExist:
            return Response({"error": "Пользователь не найден"}, status=status.HTTP_404_NOT_FOUND)

        is_like_action = (action == 'like')

        like_obj, created = LikeDislike.objects.update_or_create(
            user_from=user_from,
            user_to=user_to,
            defaults={'is_like': is_like_action}
        )

        # Logic to check for a Match (simplified for API view)
        match_occurred = False
        if is_like_action:
            reverse_like_exists = LikeDislike.objects.filter(
                user_from=user_to,
                user_to=user_from,
                is_like=True
            ).exists()

            if reverse_like_exists:
                Match.objects.update_or_create(
                    user1=min(user_from, user_to, key=lambda u: u.id),
                    user2=max(user_from, user_to, key=lambda u: u.id),
                )
                match_occurred = True

        return Response({
            "status": "success",
            "action": action,
            "match": match_occurred,
            "user_to": user_to_id
        }, status=status.HTTP_200_OK)

