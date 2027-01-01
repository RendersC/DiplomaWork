from django.contrib import admin
from django.contrib.auth.models import Group

from .models import User


admin.site.unregister(Group)  # not used: staff rights are enough


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["email", "is_active", "is_staff", "date_joined"]
    fields = ["email", "is_active", "is_staff", "date_joined"]
    readonly_fields = ["email", "date_joined"]

    def has_add_permission(self, request):
        return False  # people register themselves
