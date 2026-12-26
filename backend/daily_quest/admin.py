from django.contrib import admin
from .models import DailyQuest, UserDailyQuest

@admin.register(DailyQuest)
class DailyQuestAdmin(admin.ModelAdmin):
    list_display = ('title', 'points', 'is_active', 'created_at')
    list_filter = ('is_active', )
    search_fields = ('title', 'description')
    ordering = ('title', )

@admin.register(UserDailyQuest)
class UserDailyQuestAdmin(admin.ModelAdmin):
    list_display = ('user', 'quest', 'assigned_at', 'progress', 'is_completed', 'completed_at')
    list_filter = ('user', 'quest', 'is_completed')
    search_fields = ('user__username', 'quest__title')
    ordering = ('-assigned_at',)