from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ldap_dn = models.CharField(max_length=512, blank=True)
    last_ldap_sync_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["username"]),
            models.Index(fields=["email"]),
        ]
