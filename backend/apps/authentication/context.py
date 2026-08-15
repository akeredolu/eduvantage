# apps/authentication/context.py

from dataclasses import dataclass, field


@dataclass(slots=True)
class RequestContext:
    """
    Information attached to every authenticated request.
    Encapsulates tenant, membership, role, and permission sets.
    """

    tenant: object | None = None
    membership: object | None = None
    role: object | None = None
    permissions: frozenset[str] = field(default_factory=frozenset)
