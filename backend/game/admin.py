from django.contrib import admin
from .models import GameSession, Leaderboard

@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'level', 'is_completed', 'time_played')
    list_filter = ('user', 'level', 'is_completed')
    search_fields = ('user__username', )
    ordering = ('-score',)

@admin.register(Leaderboard)
class LeaderboardAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'rank', 'date_achieved')
    list_filter = ('date_achieved',)
    search_fields = ('user__username', )
    ordering = ('-score',)