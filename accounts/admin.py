from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    readonly_fields = ["ldap_dn", "last_ldap_sync_at"]
    fieldsets = UserAdmin.fieldsets + (
        ("LDAP", {"fields": ("ldap_dn", "last_ldap_sync_at")}),
    )
