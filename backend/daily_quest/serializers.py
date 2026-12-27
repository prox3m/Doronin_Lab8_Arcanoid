from .models import DailyQuest, UserDailyQuest
from rest_framework import serializers

class DailyQuestSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyQuest
        fields = ('id', 'title', 'description', 'quest_type', 'target_value', 'points', 'is_active', 'created_at', 'updated_at')
        read_only_fields = fields

class UserDailyQuestSerializer(serializers.ModelSerializer):
    quest = DailyQuestSerializer(read_only=True)

    class Meta:
        model = UserDailyQuest
        fields = ('id', 'user', 'quest', 'assigned_at', 'progress', 'is_completed', 'completed_at', 'created_at', 'updated_at')
        read_only_fields = fields