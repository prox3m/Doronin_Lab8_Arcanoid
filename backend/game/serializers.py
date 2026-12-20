from django.contrib.auth import get_user_model
from .models import GameSession, Leaderboard
from rest_framework import serializers

class GameSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameSession
        fields = ('id', 'user', 'game_state', 'score', 'level', 'time_played', 'is_completed', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')

class LeaderboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leaderboard
        fields = ('id', 'user', 'score', 'rank', 'date_achieved', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'score', 'rank', 'date_achieved', 'created_at', 'updated_at')