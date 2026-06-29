from django.contrib import admin

from .models import AuditEvent


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ["created_at", "actor", "action", "method", "path", "status_code", "ip_address"]
    search_fields = ["actor__username", "action", "path", "ip_address"]
    list_filter = ["action", "method", "status_code", "created_at"]
    readonly_fields = [field.name for field in AuditEvent._meta.fields]

    def has_add_permission(self, request):
        return False
