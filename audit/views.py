from oauth2_provider.contrib.rest_framework import TokenHasScope
from rest_framework import permissions, viewsets

from authorization.permissions import HasRole
from .models import AuditEvent
from .serializers import AuditEventSerializer


class AuditEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditEvent.objects.select_related("actor").all()
    serializer_class = AuditEventSerializer
    permission_classes = [permissions.IsAuthenticated, TokenHasScope, HasRole]
    required_scopes = ["admin"]
    required_roles = ["security_admin", "auditor"]
