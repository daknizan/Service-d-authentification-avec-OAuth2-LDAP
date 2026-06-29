from rest_framework import serializers

from .models import AuditEvent


class AuditEventSerializer(serializers.ModelSerializer):
    actor = serializers.StringRelatedField()

    class Meta:
        model = AuditEvent
        fields = [
            "id",
            "actor",
            "action",
            "path",
            "method",
            "status_code",
            "ip_address",
            "user_agent",
            "metadata",
            "created_at",
        ]
