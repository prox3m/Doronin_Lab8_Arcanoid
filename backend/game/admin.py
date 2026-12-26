from django.contrib import admin
from .models import GameSession, Leaderboard, ProcessedGameSession

@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'level', 'is_completed', 'time_played')
    list_filter = ('user', 'level', 'is_completed')
    search_fields = ('user__username', )
    ordering = ('-score',)

@admin.register(Leaderboard)
class LeaderboardAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'date_achieved')
    list_filter = ('date_achieved',)
    search_fields = ('user__username', )
    ordering = ('-score',)

@admin.register(ProcessedGameSession)
class ProcessedGameSessionAdmin(admin.ModelAdmin):
    list_display = ('session', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('session__user__username',)
    ordering = ('-created_at',)

    readonly_fields = ('session', 'created_at', 'updated_at')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False