from django.dispatch import receiver
from django.utils import timezone
from django_auth_ldap.backend import populate_user

from authorization.services import sync_roles_from_ldap_groups


@receiver(populate_user)
def update_user_from_ldap(sender, user, ldap_user, **kwargs) -> None:
    user.ldap_dn = getattr(ldap_user, "dn", "") or ""
    user.last_ldap_sync_at = timezone.now()
    user.save(update_fields=["ldap_dn", "last_ldap_sync_at"])
    sync_roles_from_ldap_groups(user)
