from apps.tenant_core.events.event_bus import EventBus

from apps.tenant_core.events import (
    OrganizationCreated,
)

from apps.tenant_core.repositories import (
    OrganizationRepository,
)


class OrganizationService:

    def create(self, **data):

        if OrganizationRepository.exists(
            data["code"]
        ):
            raise ValueError(
                "Organization already exists."
            )

        organization = (
            OrganizationRepository.create(
                **data
            )
        )

        EventBus.publish(

            OrganizationCreated(

                organization_id=organization.id,

                organization_code=organization.code,

                organization_name=organization.name,

            )

        )

        return organization