from rest_framework.permissions import BasePermission

from .models import Role


class HasRole(BasePermission):
    message = "Role insuffisant pour accéder à cette ressource."

    def has_permission(self, request, view) -> bool:
        required_roles = getattr(view, "required_roles", [])
        if not required_roles:
            return True
        user_roles = set(Role.objects.for_user(request.user).values_list("code", flat=True))
        return bool(user_roles.intersection(required_roles))
