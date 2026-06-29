from django.core.management.base import BaseCommand

from authorization.services import create_default_role_mapping


DEFAULT_MAPPINGS = [
    ("ldap-security-admins", "security_admin", "Security administrator"),
    ("ldap-iam-admins", "iam_admin", "IAM administrator"),
    ("ldap-auditors", "auditor", "Auditor"),
]


class Command(BaseCommand):
    help = "Create default roles and LDAP group mappings."

    def handle(self, *args, **options):
        for ldap_group, role_code, role_name in DEFAULT_MAPPINGS:
            create_default_role_mapping(ldap_group, role_code, role_name)
            self.stdout.write(self.style.SUCCESS(f"{ldap_group} -> {role_code}"))
