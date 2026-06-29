from django.conf import settings
from django.db import models


class RoleQuerySet(models.QuerySet):
    def for_user(self, user):
        if not user or not user.is_authenticated:
            return self.none()
        return self.filter(user_roles__user=user, user_roles__is_active=True).distinct()


class Role(models.Model):
    code = models.SlugField(max_length=80, unique=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    objects = RoleQuerySet.as_manager()

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return self.code


class LdapGroupRoleMapping(models.Model):
    ldap_group_name = models.CharField(max_length=255, unique=True)
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="ldap_mappings")
    is_active = models.BooleanField(default=True)

    class Meta:
        indexes = [models.Index(fields=["ldap_group_name"])]

    def __str__(self) -> str:
        return f"{self.ldap_group_name} -> {self.role.code}"


class UserRole(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_roles")
    source = models.CharField(max_length=50, default="ldap")
    is_active = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("user", "role", "source")]
        indexes = [
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["role", "is_active"]),
        ]
