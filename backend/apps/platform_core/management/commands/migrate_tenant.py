from django.core.management.base import (
    BaseCommand,
    CommandError,
)

from apps.platform_core.models import Tenant
from apps.platform_core.services.tenant_migration import (
    TenantMigrationError,
    TenantMigrationRunner,
)


class Command(BaseCommand):
    help = "Run tenant-scoped migrations for an EduVantage tenant."

    def add_arguments(self, parser):
        parser.add_argument(
            "--slug",
            required=True,
            help="Tenant slug.",
        )

    def handle(self, *args, **options):

        slug = options["slug"]

        try:
            tenant = Tenant.objects.get(
                slug=slug
            )
        except Tenant.DoesNotExist:
            raise CommandError(
                f"Tenant '{slug}' does not exist."
            )

        self.stdout.write(
            f"Tenant: {tenant.name}"
        )

        self.stdout.write(
            f"Schema: {tenant.schema_name}"
        )

        try:
            result = TenantMigrationRunner.migrate(
                tenant
            )

        except TenantMigrationError as exc:
            raise CommandError(str(exc))

        self.stdout.write(
            self.style.SUCCESS(
                "Tenant migration completed successfully."
            )
        )

        if result.applied_migrations:
            self.stdout.write(
                "Applied migrations:"
            )

            for migration in result.applied_migrations:
                self.stdout.write(
                    f"  - {migration}"
                )

        else:
            self.stdout.write(
                "No tenant migrations are currently registered."
            )
