from .models import GameSession, Leaderboard
from rest_framework import serializers

class GameSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameSession
        fields = ('id', 'user', 'game_state', 'score', 'level', 'levels_completed', 'breakables', 'time_played', 'is_completed', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')

class LeaderboardSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    rank = serializers.SerializerMethodField()
    
    class Meta:
        model = Leaderboard
        fields = ('id', 'username', 'score', 'rank', 'date_achieved')
        read_only_fields = fields

    def get_rank(self, obj):
        return Leaderboard.objects.filter(score__gt=obj.score).count() + 1