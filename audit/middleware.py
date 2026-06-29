import logging

from .models import AuditEvent

logger = logging.getLogger("audit")


class AuditMiddleware:
    SENSITIVE_PREFIXES = ("/oauth/token/", "/oauth/revoke/", "/oauth/introspect/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.path.startswith(("/api/", "/oauth/")):
            action = "oauth" if request.path.startswith("/oauth/") else "api_access"
            event = {
                "actor": request.user if getattr(request, "user", None) and request.user.is_authenticated else None,
                "action": action,
                "path": request.path,
                "method": request.method,
                "status_code": response.status_code,
                "ip_address": self._client_ip(request),
                "user_agent": request.META.get("HTTP_USER_AGENT", ""),
                "metadata": {"sensitive": request.path.startswith(self.SENSITIVE_PREFIXES)},
            }
            AuditEvent.objects.create(**event)
            logger.info("audit_event", extra={k: str(v) for k, v in event.items() if k != "actor"})
        return response

    @staticmethod
    def _client_ip(request):
        forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")
