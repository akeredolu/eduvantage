from django.db import connection

from psycopg import sql

from apps.platform_core.models import Tenant


class SchemaManager:
    """
    Infrastructure boundary for PostgreSQL schema operations.

    Tenant schemas must always be activated from a trusted Tenant
    registry record. Callers should not supply arbitrary schema names.
    """

    DEFAULT_SCHEMA = "public"

    @staticmethod
    def _validate_tenant_schema(tenant: Tenant) -> None:
        """
        Validate that the tenant contains a platform-generated schema.

        The Tenant record itself comes from the trusted platform registry.
        """

        expected_schema = (
            f"tenant_{tenant.id.hex}"
        )

        if tenant.schema_name != expected_schema:
            raise ValueError(
                "Tenant schema does not match the "
                "platform-generated schema identity."
            )

    @classmethod
    def create_for_tenant(
        cls,
        tenant: Tenant,
    ) -> None:
        """
        Create the PostgreSQL schema belonging to a tenant.
        """

        cls._validate_tenant_schema(tenant)

        with connection.cursor() as cursor:
            cursor.execute(
                sql.SQL(
                    "CREATE SCHEMA {}"
                ).format(
                    sql.Identifier(
                        tenant.schema_name
                    )
                )
            )

    @classmethod
    def drop_for_tenant(
        cls,
        tenant: Tenant,
    ) -> None:
        """
        Destructively remove a tenant schema.

        This operation should only be called by explicit administrative
        workflows.
        """

        cls._validate_tenant_schema(tenant)

        with connection.cursor() as cursor:
            cursor.execute(
                sql.SQL(
                    "DROP SCHEMA {} CASCADE"
                ).format(
                    sql.Identifier(
                        tenant.schema_name
                    )
                )
            )

    @classmethod
    def activate_for_tenant(
        cls,
        tenant: Tenant,
    ) -> None:
        """
        Activate the PostgreSQL schema belonging to the supplied tenant.
        """

        cls._validate_tenant_schema(tenant)

        with connection.cursor() as cursor:
            cursor.execute(
                sql.SQL(
                    "SET search_path TO {}, public"
                ).format(
                    sql.Identifier(
                        tenant.schema_name
                    )
                )
            )

    @classmethod
    def reset(cls) -> None:
        """
        Restore the platform-level PostgreSQL search path.
        """

        with connection.cursor() as cursor:
            cursor.execute(
                sql.SQL(
                    "SET search_path TO {}"
                ).format(
                    sql.Identifier(
                        cls.DEFAULT_SCHEMA
                    )
                )
            )

    @staticmethod
    def current_schema() -> str:
        """
        Return PostgreSQL's current effective schema.
        """

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_schema()"
            )

            result = cursor.fetchone()

        return result[0]
