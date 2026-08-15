from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class OrganizationCreated:
    """
    Domain event raised after an organization
    has been successfully created.
    """

    organization_id: UUID
    organization_code: str
    organization_name: str
