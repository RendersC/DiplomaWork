from django.contrib import admin

from .models import Analysis


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    """Job statuses only: administrators do not see photos or change results."""

    list_display = ["id", "status", "quality_reason", "model_version", "created_at", "finished_at"]
    list_filter = ["status"]
    fields = list_display
    readonly_fields = list_display

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
