from django.contrib import admin

from .models import LdapGroupRoleMapping, Role, UserRole


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "is_active"]
    search_fields = ["code", "name"]
    list_filter = ["is_active"]


@admin.register(LdapGroupRoleMapping)
class LdapGroupRoleMappingAdmin(admin.ModelAdmin):
    list_display = ["ldap_group_name", "role", "is_active"]
    search_fields = ["ldap_group_name", "role__code"]
    list_filter = ["is_active", "role"]


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ["user", "role", "source", "is_active", "assigned_at"]
    search_fields = ["user__username", "role__code"]
    list_filter = ["source", "is_active", "role"]
