from django.contrib.auth import get_user_model
from .models import Achievement, UserAchievement
from rest_framework import serializers

User = get_user_model()

class AchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Achievement
        fields = ('id', 'title', 'description', 'icon', 'points', 'is_active', 'created_at', 'updated_at')
        read_only_fields = fields

class UserAchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAchievement
        fields = ('id', 'user', 'achievement', 'unlocked_at', 'created_at', 'updated_at')
        read_only_fields = fields