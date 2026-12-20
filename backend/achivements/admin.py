from django.contrib import admin
from .models import Achievement, UserAchievement

@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ('title', 'points', 'is_active', 'created_at')
    list_filter = ('is_active', )
    search_fields = ('title', 'description')
    ordering = ('title', )

@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ('user', 'achievement', 'unlocked_at')
    list_filter = ('user', 'achievement', 'unlocked_at')
    search_fields = ('user__username', 'achievement__title')
    ordering = ('-unlocked_at',)