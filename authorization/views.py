from oauth2_provider.contrib.rest_framework import TokenHasScope
from rest_framework import permissions, viewsets

from .models import Role
from .permissions import HasRole
from .serializers import RoleSerializer


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Role.objects.prefetch_related("ldap_mappings").all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated, TokenHasScope, HasRole]
    required_scopes = ["roles"]
    required_roles = ["security_admin", "iam_admin"]
