from rest_framework import serializers
from .models import LikeDislike, Match, CustomUser

class LikeDislikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LikeDislike
        fields = ['user_from', 'user_to', 'is_like', 'timestamp']

class MatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Match
        fields = ['user1', 'user2', 'created_at']

class ProfileSerializer(serializers.ModelSerializer):
    email = serializers.ReadOnlyField(source='user.email')
    class Meta:
        model = CustomUser
        fields = ['id', 'email']
