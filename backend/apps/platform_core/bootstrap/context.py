from dataclasses import dataclass, field
from typing import Any

from apps.platform_core.models import Tenant


@dataclass(slots=True)
class BootstrapContext:
    """
    Shared context passed between bootstrap tasks.
    """

    tenant: Tenant

    state: dict[str, Any] = field(
        default_factory=dict
    )
