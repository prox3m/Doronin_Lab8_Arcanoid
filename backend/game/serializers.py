from .models import GameSession, Leaderboard
from rest_framework import serializers
from django.utils.dateparse import parse_date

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
        queryset = Leaderboard.objects.filter(score__gt=obj.score)
        request = self.context.get('request')
        if request is not None:
            date_from_value = request.query_params.get('date_from')
            date_to_value = request.query_params.get('date_to')
            if date_from_value:
                date_from = parse_date(date_from_value)
                if date_from is not None:
                    queryset = queryset.filter(date_achieved__date__gte=date_from)
            if date_to_value:
                date_to = parse_date(date_to_value)
                if date_to is not None:
                    queryset = queryset.filter(date_achieved__date__lte=date_to)
        return queryset.count() + 1