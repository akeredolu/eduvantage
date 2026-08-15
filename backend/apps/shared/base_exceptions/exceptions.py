class EduVantageError(Exception):
    """Base exception for the platform."""


class ValidationError(EduVantageError):
    """Raised when validation fails."""


class ProvisioningError(EduVantageError):
    """Raised during tenant provisioning."""


class BootstrapError(EduVantageError):
    """Raised during tenant bootstrap."""


class MigrationError(EduVantageError):
    """Raised when tenant migration fails."""
