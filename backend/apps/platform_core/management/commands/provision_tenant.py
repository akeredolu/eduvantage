from django.core.management.base import (
    BaseCommand,
    CommandError,
)

from apps.platform_core.services.tenant_provisioning import (
    TenantProvisioningError,
    TenantProvisioningService,
)


class Command(BaseCommand):
    help = (
        "Provision a new EduVantage tenant."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--name",
            required=True,
            help="Tenant organization name.",
        )

        parser.add_argument(
            "--slug",
            required=True,
            help="Unique tenant slug.",
        )

    def handle(self, *args, **options):

        name = options["name"].strip()
        slug = options["slug"].strip()

        if not name:
            raise CommandError(
                "Tenant name cannot be empty."
            )

        if not slug:
            raise CommandError(
                "Tenant slug cannot be empty."
            )

        try:
            tenant = (
                TenantProvisioningService.provision(
                    name=name,
                    slug=slug,
                )
            )

        except TenantProvisioningError as exc:
            raise CommandError(
                str(exc)
            ) from exc

        self.stdout.write(
            self.style.SUCCESS(
                "Tenant provisioned successfully."
            )
        )

        self.stdout.write(
            f"ID: {tenant.id}"
        )

        self.stdout.write(
            f"Name: {tenant.name}"
        )

        self.stdout.write(
            f"Slug: {tenant.slug}"
        )

        self.stdout.write(
            f"Schema: {tenant.schema_name}"
        )

        self.stdout.write(
            f"Status: {tenant.status}"
        )
