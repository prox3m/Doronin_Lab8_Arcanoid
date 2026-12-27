from datetime import datetime
import json

from django.contrib import admin, messages
from django.http import HttpResponse
from django.template.response import TemplateResponse
from django.urls import path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from django.utils import timezone

from .models import GameSession, Leaderboard, ProcessedGameSession


@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'level', 'is_completed', 'time_played', 'created_at')
    list_filter = ('user', 'level', 'is_completed', 'created_at')
    search_fields = ('user__username',)
    ordering = ('-score',)
    change_list_template = 'admin/game/gamesession/change_list.html'

    export_columns = {
        'username': ('Пользователь', lambda session: session.user.username),
        'created_at': ('Дата создания', lambda session: timezone.localtime(session.created_at).replace(tzinfo=None)),
        'updated_at': ('Дата изменения', lambda session: timezone.localtime(session.updated_at).replace(tzinfo=None)),
        'game_state': ('Состояние игры (JSON)', lambda session: json.dumps(session.game_state, ensure_ascii=False)),
        'score': ('Очки', lambda session: session.score),
        'level': ('Уровень', lambda session: session.level),
        'levels_completed': ('Пройдено уровней', lambda session: session.levels_completed),
        'breakables': ('Разрушено блоков', lambda session: session.breakables),
        'time_played': ('Время игры', lambda session: str(session.time_played)),
        'is_completed': ('Завершена', lambda session: 'Да' if session.is_completed else 'Нет'),
    }

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [path('export-xlsx/', self.admin_site.admin_view(self.export_xlsx_view), name='game_gamesession_export_xlsx')]
        return custom_urls + urls

    def export_xlsx_view(self, request):
        if not self.has_view_permission(request):
            self.message_user(request, 'Недостаточно прав для экспорта.', level=messages.ERROR)
            return HttpResponse(status=403)

        if request.method == 'POST':
            selected_fields = [field for field in request.POST.getlist('fields') if field in self.export_columns]
            if not selected_fields:
                context = {**self.admin_site.each_context(request), 'opts': self.model._meta, 'columns': self.export_columns, 'selected_fields': [], 'error': 'Выбери хотя бы одно поле.'}
                return TemplateResponse(request, 'admin/game/gamesession/export_xlsx.html', context, status=400)

            workbook = Workbook()
            worksheet = workbook.active
            worksheet.title = 'Игровые сессии'
            worksheet.append([self.export_columns[field][0] for field in selected_fields])

            for cell in worksheet[1]:
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill('solid', fgColor='34495E')

            queryset = self.get_queryset(request).select_related('user').order_by('-created_at')
            for session in queryset.iterator():
                worksheet.append([self.export_columns[field][1](session) for field in selected_fields])

            for column_cells in worksheet.columns:
                max_length = max(len(str(cell.value or '')) for cell in column_cells)
                worksheet.column_dimensions[column_cells[0].column_letter].width = min(max(max_length + 2, 14), 40)

            response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            filename = f'game_sessions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            workbook.save(response)
            return response

        context = {**self.admin_site.each_context(request), 'opts': self.model._meta, 'columns': self.export_columns, 'selected_fields': list(self.export_columns.keys())}
        return TemplateResponse(request, 'admin/game/gamesession/export_xlsx.html', context)


@admin.register(Leaderboard)
class LeaderboardAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'date_achieved')
    list_filter = ('date_achieved',)
    search_fields = ('user__username',)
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
