from django.contrib import admin
from django.utils.html import format_html

from .models import Analysis


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    """Job statuses only: administrators do not see photos or change results."""

    list_display = ["created_at", "state", "quality_reason", "model_version", "finished_at"]
    list_filter = ["status"]
    fields = ["id", *list_display]
    readonly_fields = fields

    @admin.display(description="status", ordering="status")
    def state(self, analysis):
        return format_html(
            '<span class="badge {}">{}</span>', analysis.status, analysis.get_status_display()
        )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
